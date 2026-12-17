"""Bounded three-role exploration, independent assertions and table generation."""

from collections import Counter, defaultdict
from dataclasses import fields, replace
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import json
import os
import re
import sys
from time import perf_counter
import types
import unittest

from upms import gateb_protocol as p


def rows(state):
    return state.ledger.records if state.ledger else ()


@lru_cache(maxsize=8192)
def phase(state):
    canceled = {row.data[0] for row in rows(state) if row.kind == "rescission"}
    phases = {item.value for item in p.Phase}
    return next((row for row in reversed(rows(state))
                 if row.kind in phases and row.digest not in canceled), None)


@lru_cache(maxsize=8192)
def facts(state):
    current = phase(state)
    return tuple(row for row in rows(state) if current and row.attempt == current.attempt)


def fact(state, kind, role=None):
    return next((row for row in reversed(facts(state)) if row.kind == kind
                 and (role is None or row.data[0] == role)), None)


def first_write_observation_required(state, *, round_11c=False):
    current = phase(state)
    intent = state.container.phase_intent
    return (intent is not None and (round_11c or intent.kind == "migration_started" or intent.data[0] == p.Check.ABANDON)
            or current is not None and (
                (current.kind == "prepared" and fact(state, "prepared_settled") is not None)
                or (current.kind == "migration_started" and fact(state, "migration_write") is None)))


def directory(role, generation=None):
    # Synthetic observations are owned by the test environment.
    persistent = generation is None
    return p.Directory(
        role, f"observed:{role}:{generation}", 101 + p.PERSISTENT_ROLES.index(role) if persistent else 201,
        "instance-fs" if persistent else f"fs:{role}:{generation}",
        "luks2" if persistent else "plain-ephemeral",
        system_identifier=f"pg:{role}" if role in ("live", "stage") else "",
        inode_generation=17 if persistent else generation,
        protection_identity="luks:instance:1" if persistent else f"ephemeral:{role}:{generation}")


def initial_observation():
    scratch_directories = (directory(role, 1) for role in p.PROFILE_SCRATCH)
    return dict(instance="example", ledger_path="external-ledger",
                directories=tuple(directory(role) for role in p.PERSISTENT_ROLES),
                boot=0, scratches=tuple(p.Scratch(item.role, (p.Generation(1, filesystem=item.filesystem),),
                                         1, 1, item) for item in scratch_directories))


def initial(rule=p.RestoreRule.VIA_TOOL):
    state = p.initial_state(rule, **initial_observation())
    return observe_trace(state, None, "no target write")


def owner_selected():
    state = p.initial_owner_selected_state(**initial_observation())
    state = observe_trace(state, None, "no target write")
    check(state.restore_rule == p.RestoreRule.VIA_TOOL and state.resume_interrupted_nonce_registration,
          "owner-selected OD-4 and OD-7 settings", state)
    return state


@lru_cache(maxsize=8192)
def rescinding_attempt(state):
    for row in reversed(rows(state)):
        if row.kind == "rescission":
            return row.attempt
        if row.kind == "rescission_clean":
            break
    return None


def fixture_digest(check, attempt):
    if check.name == "POLICY":
        return "a" * 64
    digest = "proof-" + check.value
    if attempt is not None and attempt > 1 and check.name in ATTEMPT_PROOF_CHECKS:
        return f"{digest}:attempt-{attempt}"
    return digest


@lru_cache(maxsize=512)
def evidence_values(model, serial, omit, scopes, incident, attempt, abandon_attempt):
    values = []
    for check in model.Check:
        if check == omit:
            continue
        origin = model.Actor.OWNER_TOOL if check.name in (
            "FIRST", "OWNER_CLOSE", "CLOSE_RESULT", "DISPOSE", "REREGISTER", "TERMINAL"
        ) else model.Actor.SUPERVISOR
        digest = fixture_digest(check, abandon_attempt if check.name == "ABANDON" else attempt)
        if check.name not in ("REMOVE", "DISPOSE", "CLOSE_RESULT"):
            values.append(model.Attestation(check, origin, digest,
                                            incident=incident if check.name == "POLICY" else "",
                                            attempt=abandon_attempt if check.name == "ABANDON" else None))
        if check.name in ("REMOVE", "DISPOSE", "OWNER_CLOSE", "CLOSE_RESULT"):
            values.extend(model.Attestation(check, origin, digest, role, generation,
                                            policy if check.name == "DISPOSE" else "")
                          for role, generation, policy in scopes)
    return (tuple(values), tuple((role, sha256(f"{serial}/{role}".encode()).hexdigest()) for role in model.ROLES),
            tuple((role, f"request-{serial}-{role.split(':')[-1]}") for role in model.PROFILE_SCRATCH))


@lru_cache(maxsize=4096)
def evidence(state, omit=None, *, lock=None):
    serial = 1 + sum(row.kind in ("prepared", "re_registration") for row in rows(state))
    incidents = {(role, number): row.data[0] for row in state.policy_log.records
                 if row.kind == "policy_taint_observed" for role, number in row.data[1]} if state.policy_log else {}
    scopes = tuple((slot.role, gen.number, incidents.get((slot.role, gen.number), ""))
                   for slot in state.scratches for gen in slot.generations)
    head = phase(state)
    attempt = head.attempt if head else 0
    abandon_attempt = rescinding_attempt(state) or (head.attempt if head else None)
    attestations, nonces, request_ids = evidence_values(
        p, serial, omit, scopes, state.policy_incident, attempt, abandon_attempt)
    selection = fact(state, "selected")
    write = fact(state, "migration_write")
    preparation = fact(state, "prepared") if write is not None or selection is not None else None
    if write is not None and preparation is not None and (selection is None or state.container.phase_intent):
        corrected = fact(state, "exchange") is not None
        target = "stage" if corrected else "live"
        binding = next(item for item in preparation.data[1] if item.role == target)
        scope = p.SelectionScope(write.attempt, write.digest, aid(binding))
        checks = ((p.Check.CORRECTED, p.Check.EXCHANGE, p.Check.RETAIN, p.Check.FORENSIC_GUARD)
                  if corrected else (p.Check.FORWARD,))
        attestations += tuple(replace(item, selection=scope) for item in attestations if item.check in checks)
    if selection is not None and preparation is not None:
        binding = next(item for item in preparation.data[1] if item.role == selection.data[1])
        attestations = tuple(replace(item, allocation=aid(binding)) if item.check == p.Check.RELEASE else item
                             for item in attestations)
    filesystems = tuple((slot.role, slot.generation_serial, directory(slot.role, slot.generation_serial).filesystem)
                        for slot in state.scratches)
    return p.Evidence(state, attestations, p.Enrollment(
        state.instance, "enrollment-1", state.ledger_path, "proof-" + p.Check.FIRST.value, "pending"),
        nonces, request_ids, filesystems, lock or p.LockMode.SHARED, policy_sample_clean=True,
        lifecycle_session="fixture-acquisition")


def with_proof_digest(current, check, digest, *, selection=None):
    proof, = (item for item in current.attestations if item.check is check and item.selection == selection)
    attestations = tuple(replace(item, digest=digest) if item is proof else item
                         for item in current.attestations)
    return replace(current, attestations=attestations)


def with_conflicting_proof(current, proof):
    contradictory = replace(proof, digest=sha256(("conflict:" + proof.digest).encode()).hexdigest())
    yield replace(current, attestations=(*current.attestations, contradictory))
    yield replace(current, attestations=(contradictory, *current.attestations))


def aid(binding):
    return ("aid-1", binding.filesystem, binding.protection, binding.protection_identity,
            binding.inode, binding.inode_generation, binding.nonce, binding.system_identifier)


OWNER_ACTIONS = {"authorize_first_enrollment", "begin_owner_close",
                 "owner_disposes_unavailable_scratch", "owner_resolves_unbound_scratch",
                 "authorize_re_registration", "project_supervisor_policy_incident"}
ROLE_ACTIONS = {"verify_scratch_path_removal", "request_retirement", "begin_owner_close",
                "acknowledge_and_adopt_successor", "owner_disposes_unavailable_scratch",
                "owner_resolves_unbound_scratch"}
OWNER_STEPS = OWNER_ACTIONS | {
    "activate_enrollment", "mark_enrollment_terminal", "record_restart_retirement",
    "retire_interrupted_open", "reserve_generation", "open_mapping", "publish_generation",
    "publish_readiness", "close_requested_mapping", "record_request_completion",
    "record_owner_restore", "persist_generation_taint", "clear_policy_guard", "finish_policy_invalidation",
    "record_open_intent", "record_policy_incident", "withdraw_retirement_readiness", "withdraw_policy_readiness",
}
PHASE_COMMANDS = (p.Action.START, p.Action.ABANDON, p.Action.FORWARD, p.Action.CORRECTED)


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
    lock = p.LockMode.EXCLUSIVE if actor == p.Actor.OWNER_TOOL else p.LockMode.SHARED
    return p.begin(state, action, evidence(state, omit, lock=lock), actor=actor, role=role, generation=generation)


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
    lock = p.LockMode.EXCLUSIVE if expected == p.Actor.OWNER_TOOL else p.LockMode.SHARED
    after = p.apply(state, step, actor=expected, opened=opened, evidence=evidence(state, lock=lock))
    if operation == "admit_ordinary_entry":
        check(state == after and serves(state), "admission is read-only", state, operation)
        return after
    check(state != after, "continuation advances", state, operation)
    if expected == p.Actor.OWNER_TOOL:
        check((after.ledger, after.policy_log, after.container, tuple(x.request for x in after.scratches)) ==
              (state.ledger, state.policy_log, state.container, tuple(x.request for x in state.scratches)),
              "owner does not write supervisor stores", state, operation)
    else:
        check((after.enrollment, after.readiness, after.owner_dispositions, after.replacement_authorization,
               after.policy_guard, after.policy_incident, after.policy_uncertain, after.restore_events, after.policy_projected,
               tuple(replace(slot, request=None, directory=None) for slot in after.scratches)) ==
              (state.enrollment, state.readiness, state.owner_dispositions, state.replacement_authorization,
               state.policy_guard, state.policy_incident, state.policy_uncertain, state.restore_events, state.policy_projected,
               tuple(replace(slot, request=None, directory=None) for slot in state.scratches)),
              "supervisor does not write owner stores", state, operation)
    current = phase(state)
    container = state.container
    intent = after.container.phase_intent
    if operation == "publish_phase_intent":
        check(container.phase_intent is None and after.ledger == state.ledger and
              replace(after.container, phase_intent=None) == container and intent is not None
              and intent.previous == state.ledger.tail and intent.attempt == current.attempt,
              "exact intent synced outside the ledger before the append", state, operation)
    if operation == "append_phase_intent":
        check(intent is not None and intent == container.phase_intent == rows(after)[-1]
              and rows(after)[:-1] == rows(state) and after.container == container,
              "only the exact pending record can be appended", state, operation)
    if operation in ("project_migration_started_authority", "project_selected_authority"):
        check(container.phase_intent == current and intent is None and after.container.authority == current.digest,
              "authority projection supersedes the exact intent", state, operation)
    if operation in ("register_copy_obligation", "authorize_capture_reader", "verify_image",
                     "first_migration_write") or (operation in ("publish_phase_intent", "append_phase_intent")
                                                  and intent.kind == p.Phase.STARTED):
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
        check(not slot.generations[successor - 1].retired_by and not slot.generations[successor - 1].tainted,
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
    if operation in ("begin_nonce_registration", "resume_nonce_registration"):
        observed = p._directory(state, step.role)
        intent = rows(after)[-1]
        capture = fact(state, "re_registration") or fact(state, "prepared")
        binding = next(b for b in capture.data[1] if b.role == step.role)
        check((current.kind == "prepared" and fact(state, "prepared_settled")
               or current.kind == "released" and fact(state, "released_settled"))
              and intent.kind == "nonce_registration_intent"
              and intent.data[:2] == (binding.role, binding.nonce)
              and aid(binding)[1:6] == (observed.filesystem, observed.protection,
                                         observed.protection_identity, observed.inode, observed.inode_generation)
              and observed.system_identifier == binding.system_identifier
              and intent.data[2:] == (observed.object_id, state.descriptor_session),
              "nonce effects need a settled barrier and an exact intent", state, operation)
        if operation == "begin_nonce_registration":
            check(not observed.temporary and not observed.final,
                  "initial intent requires empty nonce paths", state, operation)
            if binding.role in p.PERSISTENT_ROLES:
                check((observed.object_id, state.descriptor_session) == (binding.object_id, binding.descriptor_session)
                      or state.resume_interrupted_nonce_registration
                      and state.descriptor_session != binding.descriptor_session,
                      "persistent registration needs capture continuity or OD-7", state, operation)
        else:
            prior = fact(state, "nonce_registration_intent", step.role)
            check(state.resume_interrupted_nonce_registration and binding.role in p.PERSISTENT_ROLES
                  and prior is not None and prior.data[:2] == intent.data[:2]
                  and prior.data[3] != intent.data[3]
                  and after.nonce_sync is None and after.container == state.container
                  and after.scratches == state.scratches,
                  "resume preserves the binding and discards earlier sync results", state, operation)
    if operation in ("mark_registered", "rename_nonce", "write_nonce_temporary", "sync_nonce_temporary",
                     "remove_partial_nonce_temporary", "sync_visible_nonce", "sync_nonce_directory"):
        observed = p._directory(state, step.role)
        planned = fact(state, "re_registration") or fact(state, "prepared")
        binding = next(b for b in planned.data[1] if b.role == step.role)
        intent = fact(state, "nonce_registration_intent", step.role)
        check(intent is not None and observed.object_id
              and intent.data[1:] == (binding.nonce, observed.object_id, state.descriptor_session)
              and observed.inode == binding.inode and observed.filesystem == binding.filesystem
              and observed.inode_generation == binding.inode_generation
              and observed.protection == binding.protection
              and observed.protection_identity == binding.protection_identity
              and observed.system_identifier == binding.system_identifier,
              "positive object continuity", state, operation)
        check(not any(row.kind == "registered" and row.data[0] == binding for row in rows(state)),
              "no registered nonce replay", state, operation)
    if operation == "clear_policy_guard":
        witness = {ref for row in state.policy_log.records if row.kind == "policy_taint_observed"
                   for ref in row.data[1]}
        check(all((role, number) in witness and p._slot(state, role).generations[number - 1].tainted
                  for role, number in state.policy_uncertain), "taint before guard clearance", state)
    if operation not in ("publish_readiness", "withdraw_retirement_readiness", "withdraw_policy_readiness",
                         "project_supervisor_policy_incident"):
        check(after.readiness == state.readiness, "only owner publishes readiness", state, operation)
    if intent is not None and intent.kind == p.Phase.SELECTED and intent.data[0] == p.Check.ABANDON:
        check(not any(row.kind == "migration_started" and row.attempt == current.attempt
                      for row in rows(state)), "no abandonment after durable start", state, operation)
    selections = [row.attempt for row in rows(after) if row.kind == "selected"]
    check(len(selections) == len(set(selections)), "irrevocable selection", state, operation)
    return after


def continuation_checks(state, decision):
    operation = decision.step.operation.value
    intent = state.container.phase_intent
    names = {
        "activate_enrollment": ("FIRST",), "mark_enrollment_terminal": ("TERMINAL",),
        "project_migration_started_authority": ("IMAGE",),
        "append_phase_intent": ("IMAGE" if intent.kind == p.Phase.STARTED
                                else p.Check(intent.data[0]).name,)
        if operation == "append_phase_intent" else (),
        "project_selected_authority": (p.Check(fact(state, "selected").data[0]).name,)
        if operation == "project_selected_authority" else (),
        "project_released_authority": ("RELEASE",), "settle_released": ("RELEASE",),
        "clear_released_journal": ("RELEASE",), "clear_released_stage_marker": ("RELEASE",),
        "project_retained_original_intent": ("RETAIN",), "settle_retained_original_intent": ("RETAIN",),
        "record_restart_retirement": ("OWNER_CLOSE",), "retire_interrupted_open": ("OWNER_CLOSE",),
        "record_open_intent": ("OWNER_CLOSE",),
        "reserve_generation": ("OWNER_CLOSE",), "open_mapping": ("OWNER_CLOSE",),
        "publish_generation": ("OWNER_CLOSE",), "publish_readiness": ("OWNER_CLOSE",),
        "close_requested_mapping": ("OWNER_CLOSE",),
        "record_request_completion": ("OWNER_CLOSE", "CLOSE_RESULT"),
        "record_policy_witness": () if state.policy_sample else ("POLICY",),
        "begin_nonce_registration": ("PREPARE",), "resume_nonce_registration": ("PREPARE",),
    }.get(operation, ())
    if operation in ("append_phase_intent", "project_selected_authority") and "CORRECTED" in names:
        names += ("EXCHANGE", "RETAIN", "FORENSIC_GUARD")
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


def append_decision(state, action):
    pending = act(state, action)
    step = classify(pending).step
    check(step is not None and step.operation == p.Operation.APPEND_PHASE_INTENT,
          "decision has one exact append before projection", pending)
    return assert_edge(pending, step)


def settle(state):
    seen = set()
    while True:
        decision = classify(state)
        if decision.step is None:
            return state
        check(state not in seen, "acyclic reconciliation", state)
        seen.add(state)
        state = assert_edge(state, decision.step)


@lru_cache(maxsize=8192)
def crash_before_endpoint(before):
    return settle(p.process_crash(before))


@lru_cache(maxsize=8192)
def assert_rollback_refuses(state, *, allow_unbound=False):
    current = evidence(state)
    check(not p.may_serve(state, current), "rollback hold fences ordinary serving", state)
    for action, role, generation in command_intents(state):
        if allow_unbound and action == p.Action.RESOLVE_UNBOUND:
            continue
        try:
            plan(state, action, role, generation=generation)
        except p.Refused:
            continue
        check(False, "rollback hold refuses owner and supervisor commands", state, action.value)


def check_rollback(state, before):
    """Compare with the actual pre-append observation from the schedule."""
    rolled = p.rollback_ledger_document(state, ledger=before.ledger, policy_log=before.policy_log)
    check(rolled == replace(state, ledger=before.ledger, policy_log=before.policy_log),
          "lone rollback leaves every peer unchanged", rolled)
    decision = classify(rolled)
    reason = decision.reason
    if decision.outcome == p.Outcome.HOLD and "ledger_rollback" in _HOLD_CAUSES.get(reason, ()):
        assert_rollback_refuses(rolled)
        return ("trace-detected" if reason in _ROLLBACK_TRACES else "peer-detected"), reason
    # Reacquire in both executions. Neither is allowed to inherit a descriptor,
    # receipt, or pending sample that a crash before the lost append would lose.
    crash = p.process_crash(rolled)
    expected = crash_before_endpoint(before)
    observed = expected if crash == p.process_crash(before) else settle(crash)
    check(observed == expected and (not serves(rolled) or serves(before)),
          "rollback must hold or be crash-equivalent", rolled,
          f"cut={len(rows(before))}/{len(before.policy_log.records)} "
          f"source={len(rows(state))}/{len(state.policy_log.records)} "
          f"immediate={reason} crashed={classify(observed).reason} "
          f"expected={classify(expected).reason} differences="
          + ",".join(field.name for field in fields(state)
                     if getattr(observed, field.name) != getattr(expected, field.name)))
    return "crash-equivalent", classify(expected).reason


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


def supervisor_sample(state, incident):
    sample = p.Attestation(p.Check.POLICY, p.Actor.SUPERVISOR, "b" * 64, incident=incident)
    observed = replace(evidence(state), attestations=(sample,), policy_sample_clean=False)
    return p.sample_supervisor_policy_violation(state, incident, observed)


CAPTURE_SITES = ("sealed", ".partial", "working", "scratch:decompress")
POLICY_ORDERS = {
    "supervisor-first": ("supervisor",),
    "owner-first": ("owner",),
    "mixed": ("supervisor", "owner"),
    "repeated": ("owner", "owner"),
}
POLICY_SAMPLE_STRIDE = 200


def observe_trace(state, attempt, site):
    if site == "target write":
        return replace(state, container=replace(state.container, migration_writes=(attempt,)))
    if site == "no target write":
        return replace(state, container=replace(state.container, migration_writes=()))
    if site == "unknown target write":
        return replace(state, container=replace(state.container, migration_writes=None))
    if site == "scratch:decompress":
        return p._put_slot(state, replace(p._slot(state, site), capture_staging=(attempt,)))
    return replace(state, container=replace(state.container, capture_residue=((attempt, site),)))


def close(state, role):
    if state.readiness is not None:
        state = act(state, p.Action.CLOSE, role)
    return act(state, p.Action.CLOSE, role)


def complete_role(state, role, *, adopt=True):
    for action in (p.Action.REMOVE_PATHS, p.Action.REQUEST):
        state = settle(act(state, action, role))
    state = settle(close(state, role))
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
    if state.container.phase_intent is not None:
        yield "phase_intent", replace(state, container=replace(state.container, phase_intent=None))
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
                lost = {"number": -1, "retired_by": "", "close_request": "", "tainted": False,
                       "filesystem": ""}[field.name]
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


# Independent of the model's lookup. These are the rows actually emitted by
# the transitions, including a pending selection and the two armed owner lines.
RECORDED_CHECKS_BY_ROW = {
    "enrolled": "FIRST",
    "reader_authorized": "READER",
    "image": "IMAGE",
    "migration_write": "WRITE",
    "retain_original": "RETAIN",
    "exchange": "EXCHANGE",
    "rescission": "ABANDON",
    "scratch_paths_removed": "REMOVE",
    "owner_disposition": "DISPOSE",
    "image_retired": "IMAGE_GONE",
    "accounted": "ACCOUNT",
    "released": "RELEASE",
    "de_enrolled": "TERMINAL",
    "policy_taint_observed": "POLICY",
    "re_registration": "REREGISTER",
}
ATTEMPT_PROOF_CHECKS = (set(RECORDED_CHECKS_BY_ROW.values()) - {"FIRST", "POLICY"}
                        | {"FORWARD", "CORRECTED", "FORENSIC_GUARD"})
UNRECORDED_CHECKS = {
    "PREPARE": "a fresh stopped-source, locks and capacity preflight; the row stores allocation bindings",
    "OWNER_CLOSE": "a current owner lock and mapping recheck; the manifest stores request identity",
    "CLOSE_RESULT": "a current close attribution; the completion stores the exact request and boot",
    "FORENSIC_GUARD": "a current guard check; the plan pins it through apply, and no row stores it",
}


def recorded_check_types(state, role, generation, incident):
    current = phase(state)
    local = [row for row in rows(state) if row.attempt == 0 or current and row.attempt == current.attempt]
    if state.container.phase_intent is not None:
        local.append(state.container.phase_intent)
    if state.policy_log is not None:
        local.extend(state.policy_log.records)
    names = {RECORDED_CHECKS_BY_ROW[row.kind] for row in local
             if row.kind in RECORDED_CHECKS_BY_ROW
             and (row.kind not in ("scratch_paths_removed", "owner_disposition")
                  or row.data[:2] == (role, generation))
             and (row.kind != "policy_taint_observed" or row.data[0] == incident)}
    names.update(p.Check(row.data[0]).name for row in local if row.kind == "selected")
    if rescinding_attempt(state) is not None:
        names.add("ABANDON")
    if state.enrollment is not None:
        names.add("FIRST")
    if any(entry[1:3] == (role, generation) and entry[-2] == incident
           for entry in state.owner_dispositions):
        names.add("DISPOSE")
    if state.replacement_authorization is not None:
        names.add("REREGISTER")
    return names


def sweep_proof_substitutions(state, counts):
    recorded_by_scope = {}
    raw_proof = p._proof

    def observe(call, item):
        consulted = {}

        def trace(observed, current, check, role=None, generation=None, incident="",
                  *, allocation=None, selection=None, attempt=None):
            consulted[check, role, generation, incident, allocation, selection, attempt] = None
            return raw_proof(observed, current, check, role, generation, incident,
                             allocation=allocation, selection=selection, attempt=attempt)

        p._proof = trace
        try:
            return call(item), consulted
        except p.Refused:
            return None, consulted
        finally:
            p._proof = raw_proof

    def compare_conflicts(call, item, consulted, label, *, saved=False):
        for scope in consulted:
            proof = proofs_by_scope.get(scope)
            if proof is None:
                continue
            for order, candidate in enumerate(with_conflicting_proof(item, proof)):
                case = f"{item.lifecycle_lock.value}/{label}/{proof.check.name}/order {order + 1}"
                try:
                    result = call(candidate)
                except p.Refused as error:
                    reason = str(error)
                else:
                    # Ordinary admission exposes a boolean. Its corresponding
                    # reconcile call must also report the named hold.
                    if label == "may_serve" and result is False:
                        reason = "conflicting_attestations"
                    elif isinstance(result, p.Decision) and result.outcome == p.Outcome.HOLD:
                        reason = result.reason
                    else:
                        reason = ""
                check(reason == "conflicting_attestations", "conflicting attestations admitted", state, case)
                counts["conflict apply" if saved else "conflict decision", proof.check.name] += 1

    def compare(call, item, label):
        matching, consulted = observe(call, item)
        legacy_scopes = {(scope[0].name, *scope[1:4]) for scope in consulted}
        for name in sorted({entry[0] for entry in legacy_scopes}):
            check_type = p.Check[name]
            counts["consulted", name] += 1
            first_digest = fixture_digest(check_type, 1)
            other = replace(item, attestations=tuple(
                replace(proof, digest=(first_digest if proof.digest != first_digest
                                       else "different:" + proof.digest))
                if proof.check == check_type else proof
                for proof in item.attestations))
            changed = admitted(call, other)
            scopes = [entry[1:] for entry in legacy_scopes if entry[0] == name]
            for scope in scopes:
                if scope not in recorded_by_scope:
                    recorded_by_scope[scope] = recorded_check_types(state, *scope)
            if not any(name in recorded_by_scope[scope] for scope in scopes):
                continue
            without = replace(item, attestations=tuple(
                proof for proof in item.attestations if proof.check != check_type))
            omitted = admitted(call, without)
            case = f"{item.lifecycle_lock.value}/{label}/{name}"
            check(not advances(changed) or advances(matching),
                  "recorded digest substitute opened a held decision", state, case)
            if signature(matching) == signature(omitted):
                continue  # The effect does not depend on this consultation.
            check(signature(changed) != signature(matching), "recorded digest substitute admitted", state, case)
            step = matching.step if isinstance(matching, p.Decision) else matching
            counts["blocked", name, step.operation.value if isinstance(step, p.Step) else label] += 1
            if isinstance(step, p.Step) and step.actor == actor:
                opened = (directory(step.role, p._slot(state, step.role).opening[0])
                          if step.operation == p.Operation.OPEN_MAPPING else None)
                accepted = admitted(lambda observation: p.apply(
                    state, step, actor=actor, opened=opened, evidence=observation), other)
                check(accepted is None, "recorded digest substitute applied", state, case)
                counts["apply blocked", name, step.operation.value] += 1
        compare_conflicts(call, item, consulted, label)
        step = matching.step if isinstance(matching, p.Decision) else matching
        if isinstance(step, p.Step) and step.actor == actor:
            opened = (directory(step.role, p._slot(state, step.role).opening[0])
                      if step.operation == p.Operation.OPEN_MAPPING else None)

            def apply_saved(observation):
                return p.apply(state, step, actor=actor, opened=opened, evidence=observation)

            _, consulted_at_apply = observe(apply_saved, item)
            compare_conflicts(apply_saved, item, consulted_at_apply, step.operation.value, saved=True)

    def admitted(call, observation):
        try:
            return call(observation)
        except p.Refused:
            return None

    def advances(result):
        return result.outcome != p.Outcome.HOLD if isinstance(result, p.Decision) else bool(result)

    def signature(result):
        if isinstance(result, p.Decision):
            return result.outcome, result.reason, result.step.operation if result.step else None
        if isinstance(result, p.Step):
            return result.operation
        return result

    for lock, actor in ((p.LockMode.SHARED, p.Actor.SUPERVISOR),
                        (p.LockMode.EXCLUSIVE, p.Actor.OWNER_TOOL)):
        item = evidence(state, lock=lock)
        proofs_by_scope = {(proof.check, proof.role, proof.generation, proof.incident,
                            proof.allocation, proof.selection, proof.attempt): proof
                           for proof in item.attestations}
        compare(lambda observation: p.reconcile(state, observation), item, "reconcile")
        compare(lambda observation: p.may_serve(state, observation), item, "may_serve")
        for action, role, generation in command_intents(state):
            if (action.value in OWNER_ACTIONS) != (actor == p.Actor.OWNER_TOOL):
                continue
            compare(lambda observation: p.begin(state, action, observation, actor=actor,
                                                role=role, generation=generation), item, action.name)
    counts["states"] += 1


def proof_sweep_paths():
    """Replay each principal selection route with one permitted scratch ordering."""
    for choice in (p.Action.ABANDON, p.Action.FORWARD, p.Action.CORRECTED):
        state = owner_selected()

        def advance(action, role=None, *, reconcile=True):
            nonlocal state
            yield state
            state = act(state, action, role)
            while reconcile and (decision := classify(state)).step is not None:
                yield state
                state = assert_edge(state, decision.step)

        for action in (p.Action.AUTHORIZE, p.Action.ENROLL, p.Action.PREPARE,
                       p.Action.INVENTORY, p.Action.READER, p.Action.IMAGE):
            yield from advance(action)
        if choice != p.Action.ABANDON:
            for action in (p.Action.START, p.Action.WRITE):
                yield from advance(action)
        if choice == p.Action.CORRECTED:
            yield from advance(p.Action.RETAIN_ORIGINAL)
            yield state  # Retention settled and the external move has not occurred.
            state = swap(state)
            yield from advance(p.Action.EXCHANGE)
        yield from advance(choice)
        for role in p.PROFILE_SCRATCH:
            for action in (p.Action.REMOVE_PATHS, p.Action.REQUEST):
                yield from advance(action, role)
            yield from advance(p.Action.CLOSE, role, reconcile=False)
            yield from advance(p.Action.CLOSE, role)
            yield from advance(p.Action.ADOPT, role)
        for action in (p.Action.RETIRE_IMAGE, p.Action.SEAL, p.Action.ACCOUNT, p.Action.RELEASE):
            yield from advance(action)
        if choice != p.Action.CORRECTED:  # Retained custody prevents de-enrollment.
            yield from advance(p.Action.DEENROLL)
        yield state


def planned_commands(state):
    for action, role, generation in command_intents(state):
        try:
            yield plan(state, action, role, generation=generation)
        except p.Refused:
            continue


def owner_admissions(state):
    admitted = set()
    for action, role, generation in command_intents(state):
        if action.value not in OWNER_ACTIONS:
            continue
        try:
            plan(state, action, role, generation=generation)
        except p.Refused:
            continue
        admitted.add((action, role, generation))
    return admitted


def command_edges(state, counts, *, principal):
    for action, role, generation in command_intents(state):
        if principal and (action in (p.Action.ADMIT, p.Action.AUTHORIZE_REREGISTER,
                                     p.Action.REREGISTER, p.Action.RESOLVE_UNBOUND)
                          or action == p.Action.PREPARE and any(r.kind == "released" for r in rows(state))
                          or action == p.Action.RESCIND and any(r.kind == "rescission" for r in rows(state))):
            continue
        if principal and action == p.Action.RETIRE_IMAGE and any(
            row.kind == "scratch_paths_removed" and row.data[0] not in closed_roles(state) for row in facts(state)
        ):
            continue
        if principal and role is not None:
            # An owner lifecycle transaction has one in-flight request. The
            # selection of the next role is unrestricted.
            in_flight = next((row.data[0] for row in facts(state)
                              if row.kind == "scratch_paths_removed"
                              and row.data[0] not in closed_roles(state)), None)
            if in_flight is not None and role != in_flight:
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
        operation = step.operation.value
        if action in PHASE_COMMANDS:
            intent = after.container.phase_intent
            expected = (p.Phase.STARTED, None) if action == p.Action.START else (
                p.Phase.SELECTED, p.CHECKS[action])
            check(intent is not None and (intent.kind, intent.data[0] if intent.kind == p.Phase.SELECTED
                                          else None) == expected,
                  "published intent fixes the requested decision", state, action.value)
            operation += f"/{action.value}"
        yield operation + (f"/{role}" if role else ""), after


def serves(state):
    return p.may_serve(state, evidence(state))


def ordinal_ranges(ordinals):
    first = last = ordinals[0]
    for ordinal in ordinals[1:]:
        if ordinal != last + 1:
            yield str(first) if first == last else f"{first}–{last}"
            first = ordinal
        last = ordinal
    yield str(first) if first == last else f"{first}–{last}"


def loss_must_hold(state, label):
    if (label.startswith(("ledger_", "policy_witness_row", "policy_log_missing")) or label == "enrollment_line"
            and bool(rows(state)) and not state.booting
            or label.endswith((":generation_serial", ":number", ":retired_by", ":close_request",
                               ":close_intents", ":completions", ":filesystem"))
            or ":generation:" in label
            or label.endswith(":tainted") and not state.policy_guard
            or label in ("restore_event_body", "restore_serial")):
        return True
    if label == "journal":
        current = phase(state)
        return current is not None and current.kind != "released" and state.container.authority == current.digest
    if label == "phase_intent":
        return rows(state)[-1] == state.container.phase_intent
    return False


TERMINAL_HOLDS = {
    "enrollment_terminal": "Completed de-enrollment ends this enrollment.",
    "owner_restore_pending_provenance": "The recorded restore requires independent owner provenance.",
    "restore_history_missing": "A surviving restore serial cannot authenticate the missing history.",
    "interrupted_registration_descriptor_lost": "An unregistered persistent binding lost its descriptor and has no exact pre-barrier rescission route under the default hold setting.",
    "started_recovery_path_unproved": "Durable start precludes abandonment. Unavailable original scratch has been accounted for and this model has neither a current first-write path nor a proven migration result.",
}

# Consult these reasons only in a trace that actually injected loss or damaged
# evidence. A policy incident or clean restart with the same reason must exit.
EVIDENCE_LOSS_HOLDS = {
    "J_missing_after_A": "Authority survives without the journal proving the prepared prefix.",
    "close_intent_field_missing": "The owner's close intent no longer agrees with generation history.",
    "close_readiness_unverified": "The close lacks its measured scratch identity or readiness evidence.",
    "de_enrollment_release_unverified": "The de-enrollment record lacks its released predecessor projection.",
    "directory_continuity_unproved": "The bound location or required inode generation differs.",
    "selected_live_allocation_unproved": "The actual live slot no longer proves the immutable selected allocation.",
    "nonce_present_without_registration_intent": "Published or temporary nonce bytes have no authorizing registration intent.",
    "generation_disposition_missing": "A consumed generation lost its retirement attribution.",
    "generation_filesystem_missing": "The reserved generation lost its filesystem identity.",
    "generation_history_missing": "The generation serial and surviving history no longer agree.",
    "host_generation_not_ready": "Live generation evidence or a prerequisite projection was lost.",
    "ledger_missing_or_chain_broken": "The sole ledger copy or its chain proof is unavailable.",
    "owner_enrollment_line_missing": "The sovereign enrollment line is missing.",
    "persistent_allocation_not_ready": "A persistent directory or its measured identity is unavailable.",
    "phase_authority_missing_or_stale": "The phase authority no longer matches the ledger.",
    "phase_fence_missing_or_stale": "The preceding journal or the stage fence differs before the phase projects.",
    "phase_journal_missing_or_stale": "The projection journal is unavailable or stale.",
    "policy_continuity_record_missing": "The policy guard and sampled incident scope no longer agree.",
    "policy_history_missing": "The independent policy witness chain is unavailable.",
    "prepared_authority_missing_after_stage_fence": "The stage fence survived its authority.",
    "registered_nonce_missing_or_unverified": "The registered nonce bytes are absent or differ, or an unexpected temporary remains.",
    "release_fence_lost_before_settlement": "Release lost its custody fence before settlement.",
    "rescinded_preparation_continuity_unproved": "The rescission cannot authenticate the surviving directories.",
    "retained_original_intent_missing": "The retained-original assertion lacks its durable owner intent.",
    "retirement_completion_missing": "Request-specific retirement lost its completion evidence.",
    "retirement_request_binding_mismatch": "The request no longer matches its authorizing ledger record.",
    "retirement_request_missing_after_close_intent": "The close intent survived its exact request.",
    "settled_phase_authority_missing_or_stale": "The settled phase lost its authority projection.",
    "settled_phase_projection_missing_or_stale": "The settled phase lost its journal or fence.",
    "settled_prepared_projection_missing_or_stale": "The settled preparation lost an exact projection record.",
    "stage_fence_missing_or_stale": "The active stage fence was lost after projecting authority.",
    "successor_lineage_or_readiness_unverified": "A successor lost the evidence required for adoption.",
    "unacknowledged_request_missing": "An attributed close survived its unacknowledged request.",
    "unexpected_nonce_file": "A malformed or unexpected nonce cannot establish registration.",
    "unpublished_mapping_unverified": "The unpublished mapping lacks the observed filesystem identity.",
}

# Classify the actual perturbation. An unrelated loss cannot excuse a hold.
_FIELD_CAUSES = {
    "authority": "authority", "journal": "journal", "stage_marker": "fence",
    "retained_intent": "retained", "enrollment_line": "enrollment", "readiness": "readiness",
    "policy_sample": "policy_guard", "policy_guard": "policy_guard", "policy_log_missing": "policy_log",
    "restore_event_body": "restore_history", "restore_serial": "restore_history",
    "generation_serial": "generation_record", "number": "generation_record",
    "current": "generation_record", "opening": "generation_record", "retired_by": "generation_record",
    "filesystem": "generation_filesystem", "close_intents": "close_intent",
    "close_request": "close_intent", "completions": "completion", "request": "request",
    "tainted": "taint_field", "nonce_final": "nonce", "nonce_temporary": "nonce",
}

_HOLD_CAUSES = {
    "J_missing_after_A": {"journal"},
    "close_intent_field_missing": {"close_intent"},
    "close_readiness_unverified": {"readiness", "directory", "generation_record"},
    "de_enrollment_release_unverified": {"authority", "journal", "fence", "restore"},
    "directory_continuity_unproved": {"directory", "restore"},
    "selected_live_allocation_unproved": {"directory", "restore"},
    "nonce_present_without_registration_intent": {"nonce", "directory", "restore"},
    "generation_disposition_missing": {"generation_record"},
    "generation_filesystem_missing": {"generation_filesystem"},
    "generation_history_missing": {"generation_record"},
    "host_generation_not_ready": {"readiness", "directory", "generation_record",
                                  "authority", "journal", "fence", "taint_field", "restore"},
    "ledger_missing_or_chain_broken": {"ledger"},
    "owner_enrollment_line_missing": {"enrollment"},
    "persistent_allocation_not_ready": {"directory", "restore"},
    "phase_authority_missing_or_stale": {"authority", "restore"},
    "phase_fence_missing_or_stale": {"journal", "fence", "restore"},
    "phase_journal_missing_or_stale": {"journal", "restore"},
    "policy_continuity_record_missing": {"policy_guard"},
    "policy_history_missing": {"policy_log"},
    "prepared_authority_missing_after_stage_fence": {"authority", "restore"},
    "registered_nonce_missing_or_unverified": {"nonce", "directory", "restore"},
    "release_fence_lost_before_settlement": {"journal", "fence", "restore"},
    "rescinded_preparation_continuity_unproved": {"directory", "descriptor", "nonce", "restore"},
    "rescission_cleanup_unverified": {"authority", "journal", "fence", "restore"},
    "retained_original_intent_missing": {"retained", "restore"},
    "retirement_completion_missing": {"completion"},
    "retirement_request_binding_mismatch": {"wrong_request"},
    "retirement_request_missing_after_close_intent": {"request"},
    "settled_phase_authority_missing_or_stale": {"authority", "restore"},
    "settled_phase_projection_missing_or_stale": {"journal", "fence", "restore"},
    "settled_prepared_projection_missing_or_stale": {"authority", "journal", "fence", "restore"},
    "stage_fence_missing_or_stale": {"fence", "restore"},
    "successor_lineage_or_readiness_unverified": {"readiness", "directory", "generation_record"},
    "taint_manifest_field_missing": {"taint_field", "policy_guard"},
    "unacknowledged_request_missing": {"request"},
    "unexpected_nonce_file": {"nonce"},
    "unexpected_nonce_temporary": {"nonce"},
    "unpublished_mapping_unverified": {"directory", "generation_record"},
}
EVIDENCE_LOSS_HOLDS.update({
    "rescission_cleanup_unverified": "The remaining custody projections disagree with the rescission.",
    "taint_manifest_field_missing": "The supervisor witness survives without its owner taint projection.",
    "unexpected_nonce_temporary": "Registration has a temporary with unexplained bytes.",
    "capture_residue_without_authorization": "An attempt-derived capture path survives without its prepared, inventory and reader records.",
    "migration_write_without_authorization": "A surviving target write has lost its authorizing write prefix.",
    "migration_write_observation_unknown": "A decision may require absence, but the target observation is unavailable.",
    "phase_intent_prefix_unproved": "The pending decision cannot be completed against the surviving ledger prefix and fences.",
    "phase_intent_missing_after_append": "The raw start or selection has neither its pending intent nor its authority projection.",
    "phase_intent_revalidation_required": "The pending record lacks the current proof needed for its exact append.",
    "projected_policy_witness_missing": "The owner retained a projection receipt without its exact supervisor witness.",
    "owner_disposition_authorization_missing": "The owner retained a disposition without its exact ledger scope or request/removal record.",
    "owner_disposition_fence_missing_or_stale": "A pending owner disposition has ledger scope but its active fences disagree.",
    "completed_request_authorization_missing": "An owner completion outlived its exact request authorization.",
    "taint_witness_missing": "A generation's owner taint survives without a witness for that generation.",
    "expected_enrollment_missing": "The active owner line survives its first enrollment record.",
    "terminal_enrollment_mismatch": "The terminal owner line survives without a matching de-enrollment record.",
    "custody_residue_without_attempt": "A surviving custody projection has no effective attempt.",
    "unexpected_retained_original_intent": "A retained-original intent survives without its authorizing record.",
    "prepared_authority_mismatch": "The prepared authority names a different ledger prefix.",
    "prepared_journal_missing_or_stale": "The prepared journal names a different ledger prefix.",
})

_ROLLBACK_TRACES = {
    "capture_residue_without_authorization", "migration_write_without_authorization",
    "nonce_present_without_registration_intent", "directory_continuity_unproved",
    "selected_live_allocation_unproved", "rescinded_preparation_continuity_unproved",
}
_ROLLBACK_PEERS = {
    "projected_policy_witness_missing", "owner_disposition_authorization_missing",
    "owner_disposition_fence_missing_or_stale",
    "completed_request_authorization_missing", "taint_witness_missing", "expected_enrollment_missing",
    "terminal_enrollment_mismatch", "custody_residue_without_attempt", "unexpected_retained_original_intent",
    "prepared_authority_mismatch", "prepared_journal_missing_or_stale", "stage_fence_missing_or_stale",
    "settled_prepared_projection_missing_or_stale", "settled_phase_authority_missing_or_stale",
    "settled_phase_projection_missing_or_stale", "phase_authority_missing_or_stale",
    "phase_fence_missing_or_stale", "phase_journal_missing_or_stale", "release_fence_lost_before_settlement",
    "unacknowledged_request_missing", "retirement_request_binding_mismatch", "rescission_cleanup_unverified",
    "phase_intent_prefix_unproved",
}
for _reason in _ROLLBACK_TRACES | _ROLLBACK_PEERS:
    _HOLD_CAUSES.setdefault(_reason, set()).add("ledger_rollback")
_HOLD_CAUSES["owner_disposition_fence_missing_or_stale"].update({"authority", "journal", "fence", "restore"})
_HOLD_CAUSES.update({
    "phase_intent_missing_after_append": {"phase_intent", "restore"},
    "phase_intent_revalidation_required": {"phase_intent_proof"},
    "migration_write_observation_unknown": {"write_observation", "ledger_rollback"},
})
_HOLD_CAUSES["phase_intent_prefix_unproved"].add("restore")
_FIELD_CAUSES["phase_intent"] = "phase_intent"


def incident_cause(label):
    if label.startswith(("loss:", "sample_then_loss:")):
        field = label.rsplit(":", 1)[-1]
        if re.match(r"loss:ledger_(file|tail|row_)", label):
            return "ledger"
        if label.startswith("loss:policy_witness_row:"):
            return "policy_log"
        if re.search(r":generation:[0-9]+$", label):
            return "generation_record"
        return _FIELD_CAUSES.get(field)
    kind = label.partition(":")[0]
    return {
        "directory_removed": "directory", "inode_reuse": "nonce",
        "inode_reuse_preserved_nonce": "directory", "generation_missing": "directory",
        "restore_intent": "restore",
        "malformed_final": "nonce", "partial_temporary": "nonce",
        "wrong_request": "wrong_request", "restore": "restore",
        "restore_lost_body": "restore_history", "registration_descriptor_lost": "descriptor",
        "process_crash_local_sync_lost": "descriptor", "process_crash_registration_prefix": "descriptor",
        "host_restart_every_principal_state": "restart", "sampled_policy_violation": "policy",
        "supervisor_first_policy_violation": "policy",
        "ledger_rollback": "ledger_rollback",
    }.get(kind)


EXIT_EDGES = 10
EXIT_RECONCILIATION = 64


def terminal_cause(state, reason, cause, restarted):
    if reason == "enrollment_terminal":
        return bool(state.enrollment and state.enrollment.status == "terminal"
                    and phase(state) and phase(state).kind == "de_enrolled")
    if reason == "owner_restore_pending_provenance":
        return cause == "restore" and bool(state.restore_events)
    if reason == "restore_history_missing":
        return cause == "restore_history" and state.restore_serial != len(state.restore_events)
    if reason == "interrupted_registration_descriptor_lost":
        if state.resume_interrupted_nonce_registration:
            return False
        if cause not in {"descriptor", "restart", "directory", "nonce", "restore"} and not (
            cause == "policy" and restarted
        ):
            return False
        capture = fact(state, "re_registration") or fact(state, "prepared")
        if capture is None:
            return False
        registered = {row.data[0].nonce for row in rows(state) if row.kind == "registered"}
        for binding in capture.data[1]:
            if binding.role not in p.PERSISTENT_ROLES or binding.nonce in registered:
                continue
            intent = fact(state, "nonce_registration_intent", binding.role)
            session = intent.data[3] if intent and intent.data[1] == binding.nonce else binding.descriptor_session
            item = p._directory(state, binding.role)
            if (item is not None and item.object_id and session != state.descriptor_session
                    and aid(binding)[1:6] == (item.filesystem, item.protection, item.protection_identity,
                                             item.inode, item.inode_generation)
                    and binding.system_identifier == item.system_identifier):
                return True
        return False
    if reason == "started_recovery_path_unproved":
        return (phase(state) is not None and phase(state).kind == "migration_started"
                and not fact(state, "migration_write")
                and any(row.kind == "owner_disposition" for row in facts(state))
                and (cause == "restart" or restarted
                     or any(item.retired_by == "restart"
                            for slot in state.scratches for item in slot.generations)))
    return False


def exit_witness(state, decision, candidates=None, *, bound=EXIT_EDGES, restart=True, cache=None,
                 cause=None, restarted=False):
    """Return explicit edge count and the reason at the end of a concrete path."""
    if cache is None:
        cache = {}
    key = state, restart, cause, restarted
    known = cache.get(key)
    if known is not None and known[0] <= bound:
        return known
    for effects in range(EXIT_RECONCILIATION + 1):
        if decision.outcome == p.Outcome.PROCEED:
            return 0, decision.reason
        if decision.reason in TERMINAL_HOLDS:
            return (0, decision.reason) if terminal_cause(state, decision.reason, cause, restarted) else None
        if decision.step is None:
            break
        if effects == EXIT_RECONCILIATION:
            check(False, "exit reconciliation exceeded bound", state)
        state = assert_edge(state, decision.step)
        decision = classify(state)
        candidates = None
    if not bound or p._loss_or_restore(state):
        return None

    def children():
        if candidates is None:
            yield from ((assert_edge(state, step), restart) for step in planned_commands(state))
        else:
            yield from ((after, restart) for _, after in candidates)
        if decision.reason == "awaiting_exact_gate_c_slot_move":
            yield swap(state), restart
        if restart:
            yield p.host_restart(state, str(state.boot) + "/owner-restart"), False

    for after, can_restart in children():
        if after != state:
            witness = exit_witness(after, classify(after), bound=bound - 1, restart=can_restart, cache=cache,
                                   cause=cause, restarted=restarted or restart and not can_restart)
            if witness is not None:
                distance, target = witness
                cache[key] = distance + 1, target
                return cache[key]
    return None


def exit_distance(state, decision, *, bound=EXIT_EDGES, restart=True):
    witness = exit_witness(state, decision, bound=bound, restart=restart)
    return witness[0] if witness is not None else None


CLEAN_INTERRUPTS = {"host_restart_every_principal_state", "process_crash_registration_prefix",
                    "process_crash_local_sync_lost"}
POST_INTENT_OPERATIONS = {
    "write_nonce_temporary", "sync_nonce_temporary", "remove_partial_nonce_temporary",
    "rename_nonce", "sync_visible_nonce", "sync_nonce_directory", "mark_registered",
}


def descriptor_loss_reason(role):
    return ("interrupted_registration_descriptor_lost" if role in p.PERSISTENT_ROLES
            else "interrupted_scratch_registration_descriptor_lost")


class Exploration:
    def __init__(self, rule, out):
        self.rule = rule
        self.out = out
        self.counts = Counter()
        self.ops = Counter()
        self.groups = {}
        self.incident_commands = {}
        self.exceptions = Counter()
        self.exit_targets = Counter()
        self.clean_terminal_endpoints = Counter()
        self.clean_terminal_targets = Counter()
        self.exit_cache = {}
        self.exit_checks = {}
        self.failures = {}
        self.schedules = set()
        self.omission_states = set()
        self.rollbacks = Counter()
        self.injected_states = Counter()
        self.injected_rollbacks = Counter()
        self.decision_cuts = Counter()
        self.incident_cut_states = set()
        self.unknown_decision_changes = defaultdict(list)
        self.round_11d_decision_changes = defaultdict(list)
        self.proof_sweep = Counter()
        self.absence_admissions = defaultdict(list)
        self.owner_admitted = Counter()
        self.policy_eligible = 0

    def continuation(self, state, decision):
        operation = decision.step.operation
        intent = state.container.phase_intent
        selection = (intent.data[0] if operation == p.Operation.APPEND_PHASE_INTENT
                     and intent.kind == p.Phase.SELECTED else None)
        signature = (operation, decision.step.role, phase(state).kind if phase(state) else None, selection)
        if signature not in self.omission_states:
            self.omission_states.add(signature)
            self.counts["continuation attestation omissions"] += continuation_checks(state, decision)
        self.ops[decision.step.operation.value] += 1
        return assert_edge(state, decision.step)

    def incident(self, state, label, *, must_hold=False, origin=None, depth=2):
        self.counts["incident traces"] += 1
        suffix = label.startswith("command:")
        if suffix:
            self.counts["first-command suffix traces"] += 1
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
            after = self.continuation(state, decision)
            if decision.step.operation == p.Operation.APPEND_PHASE_INTENT:
                population = "first-command suffix" if suffix else "incident"
                key = population, state
                if key not in self.incident_cut_states:
                    self.incident_cut_states.add(key)
                    self.phase_decision_cuts(state, after, population=population)
            state = after
        if label in CLEAN_INTERRUPTS and decision.reason in TERMINAL_HOLDS:
            self.clean_terminal_endpoints[label, decision.reason] += 1
        accepted = self.probe(state, decision, depth=depth, origin=origin or label)
        self.counts["incident recovery visits"] += len(seen)
        key = tuple(path), accepted
        group = self.groups.setdefault(key, len(self.groups) + 1)
        return group, state

    def probe(self, state, decision, *, depth, origin):
        key = state, depth, incident_cause(origin)
        if key in self.incident_commands:
            self.verify_exit(state, decision, origin)
            return self.incident_commands[key]
        edges = () if p._loss_or_restore(state) else tuple(command_edges(state, self.counts, principal=False))
        self.verify_exit(state, decision, origin, edges)
        accepted = tuple(name for name, _ in edges)
        self.incident_commands[key] = accepted
        self.counts[f"depth-{depth} endpoints"] += 1
        self.counts["incident commands admitted"] += len(edges)
        if decision.outcome == p.Outcome.PROCEED:
            check(bool(edges), "PROCEED has an admissible command", state, decision.reason)
        if depth > 1:
            for name, child in edges:
                if child != state:
                    self.incident(child, "command:" + name, origin=origin, depth=depth - 1)
        return accepted

    def verify_exit(self, state, decision, origin, edges=None):
        cause = incident_cause(origin)
        key = state, cause
        if key not in self.exit_checks:
            self.exit_checks[key] = exit_witness(state, decision, edges, cache=self.exit_cache, cause=cause)
            witness = self.exit_checks[key]
            if witness is not None and decision.reason not in TERMINAL_HOLDS:
                self.counts["endpoints with bounded exit"] += 1
                self.counts["longest exit in explicit/environment edges"] = max(
                    self.counts["longest exit in explicit/environment edges"], witness[0])
        witness = self.exit_checks[key]
        if witness is not None:
            self.exit_targets[witness[1]] += 1
            if decision.reason in TERMINAL_HOLDS:
                self.exceptions[decision.reason, "terminal"] += 1
            if origin in CLEAN_INTERRUPTS and witness[1] in TERMINAL_HOLDS:
                self.clean_terminal_targets[origin, witness[1]] += 1
        elif cause in _HOLD_CAUSES.get(decision.reason, ()):
            self.exceptions[decision.reason, "evidence loss"] += 1
        else:
            self.failures.setdefault((origin, decision.reason), state)

    def incidents(self, state, decision, snapshot, previous):
        groups = defaultdict(list)

        def run(label, after, *, hold=False):
            group, terminal = self.incident(after, label, must_hold=hold)
            groups[group].append(label)
            if label == "host_restart_every_principal_state":
                self.counts["principal restart placements"] += 1
            return terminal

        role_order = [p.PROFILE_SCRATCH.index(row.data[0]) for row in facts(state)
                      if row.kind == "scratch_paths_removed"]
        canonical = role_order == list(range(len(role_order))) and (
            not fact(state, "image_retired") or closed_roles(state) == set(p.PROFILE_SCRATCH))
        if not canonical:
            run("host_restart_every_principal_state", p.host_restart(state, 1))
            return "; ".join(f"I{key} " + ", ".join(labels) for key, labels in groups.items())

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
            if item.final:
                run(f"inode_reuse_preserved_nonce:{role}", p.process_crash(changed_directory(
                    state, role, object_id=item.object_id + "/replacement", inode_generation=item.inode_generation + 1)))
                run(f"generation_missing:{role}", changed_directory(state, role, inode_generation=-1))
            if decision.step and decision.step.role == role:
                op = decision.step.operation
                if op == p.Operation.WRITE_NONCE_TEMPORARY:
                    run(f"partial_temporary:{role}", changed_directory(state, role, temporary="partial"))
                    run(f"malformed_final:{role}", changed_directory(state, role, final="malformed"), hold=True)
                    run(f"registration_descriptor_lost:{role}", p.process_crash(state),
                        hold=role not in p.PERSISTENT_ROLES or not state.resume_interrupted_nonce_registration)
                if op == p.Operation.SYNC_VISIBLE_NONCE:
                    run(f"rename_did_not_persist:{role}", changed_directory(
                        state, role, final="", temporary=item.final))
        if (decision.step and (decision.step.role in p.ROLES and "nonce" in decision.step.operation.value
                               or decision.step.operation.value in (
                                   "project_prepared_journal", "project_prepared_authority",
                                   "install_stage_fence", "settle_prepared", "mark_registered",
                                   "clear_rescinded_journal", "finish_rescission"))
                and state.nonce_sync is None):
            run("process_crash_registration_prefix", p.process_crash(state))
            self.counts["other process crash placements"] += 1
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
            check(guarded.readiness is None, "owner withdraws readiness before sampling", state)
            run("sampled_policy_violation", guarded)
            run("sample_then_loss:policy_sample", replace(guarded, policy_uncertain=()), hold=True)
            run("sample_then_loss:policy_guard", replace(guarded, policy_guard=False), hold=True)
            # The focused test covers crashes on both sides of this append.
            if decision.reason in ("awaiting_exchange_attestation", "settled_protocol_state"):
                run("supervisor_first_policy_violation", supervisor_sample(state, "supervisor-sample"))
        run("host_restart_every_principal_state", p.host_restart(state, 1))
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

    def trace_rollbacks(self, state, decision, earlier, authorizer, site, reason):
        observed = observe_trace(state, authorizer.attempt, site)
        authorized = classify(observed)
        check((authorized.outcome, authorized.reason) == (decision.outcome, decision.reason),
              "authorized trace preserves the principal classification", observed, site)
        self.injected_states[site] += 1
        append = rows(state).index(authorizer)
        for before in earlier:
            # The trace already exists at every baseline after its authorizer.
            retained = len(rows(before)) > append
            if retained:
                before = observe_trace(before, authorizer.attempt, site)
            outcome, found = check_rollback(observed, before)
            check(found != reason if retained else (outcome, found) == ("trace-detected", reason),
                  "trace holds exactly on loss of its authorizer", observed, f"{site}/{found}")
            self.injected_rollbacks[site, outcome, found] += 1

    def compare_first_write_admission(self, absent, unknown, ordinal):
        # Probe begin independently of the reconcile and serving scope oracle.
        for action in (p.Action.ABANDON, p.Action.START, p.Action.WRITE, p.Action.RESCIND):
            try:
                plan(absent, action)
            except p.Refused:
                pass
            else:
                self.absence_admissions[action].append(ordinal)
            try:
                plan(unknown, action)
            except p.Refused:
                pass
            else:
                check(False, "unknown first-write observation refuses command admission", unknown, action.value)
            self.counts["first-write admission pairs"] += 1

    def unknown_write_rollbacks(self, state, decision, earlier, write, ordinal):
        site = "unknown target write"
        reason = "migration_write_observation_unknown"
        unknown = observe_trace(state, None, site)
        self.compare_first_write_admission(state, unknown, ordinal)
        absent_owner = owner_admissions(state)
        unknown_owner = owner_admissions(unknown)
        check(unknown_owner == absent_owner, "principal owner admissions match with unknown and absence",
              unknown, str(unknown_owner ^ absent_owner))
        self.owner_admitted.update(action for action, _, _ in unknown_owner)
        self.counts["principal owner admission comparisons"] += 1
        found = classify(unknown)
        dependent = first_write_observation_required(state)
        ordinary = serves(unknown)
        if dependent:
            check((found.outcome, found.reason, ordinary) == (p.Outcome.HOLD, reason, False),
                  "unknown fences paths that require the target observation", unknown)
        else:
            check((found.outcome, found.reason, ordinary) ==
                  (decision.outcome, decision.reason, serves(state)),
                  "unknown preserves decisions outside the first-write boundary", unknown)
        absent_result = decision.outcome.value, decision.reason, serves(state)
        held = p.Outcome.HOLD.value, reason, False
        round_11 = held if write is None else absent_result
        round_11c = held if first_write_observation_required(state, round_11c=True) else absent_result
        current = found.outcome.value, found.reason, ordinary
        if round_11 != round_11c:
            self.unknown_decision_changes[round_11, round_11c].append(ordinal)
        if round_11c != current:
            self.round_11d_decision_changes[round_11c, current].append(ordinal)
        self.injected_states[site] += 1
        if not write:
            return
        for before in earlier:
            baseline = observe_trace(before, None, site)
            rolled = replace(unknown, ledger=before.ledger, policy_log=before.policy_log)
            kind, found = check_rollback(unknown, baseline)
            if first_write_observation_required(rolled):
                if found != reason:
                    absent_cut = observe_trace(rolled, None, "no target write")
                    check(classify(absent_cut).reason == found and kind in ("peer-detected", "trace-detected"),
                          "earlier rollback hold persists with either write observation", rolled, found)
                else:
                    check((kind, found) == ("peer-detected", reason),
                          "unknown rollback fences the first-write boundary", rolled, found)
            else:
                check(kind == "crash-equivalent" or found != reason,
                      "unknown rollback respects the first-write boundary", rolled, found)
            self.injected_rollbacks[site, kind, found] += 1

    def phase_decision_cuts(self, pending, appended, *, population):
        intent = pending.container.phase_intent
        label = intent.kind if intent.kind == p.Phase.STARTED else intent.data[0]
        rolled = p.rollback_ledger_document(appended, ledger=pending.ledger, policy_log=pending.policy_log)
        check(rolled == pending, "append rollback and pre-append crash have the same durable state", rolled)
        for cut, observed in (("crash after intent", pending), ("ledger rollback after append", rolled)):
            crashed = p.process_crash(observed)
            assert_rollback_refuses(crashed, allow_unbound=population in ("incident", "first-command suffix"))
            decision = classify(crashed)
            check(decision.step is not None and decision.step.operation == p.Operation.APPEND_PHASE_INTENT
                  and assert_edge(crashed, decision.step) == p.process_crash(appended),
                  "cut completes only the exact pending record", crashed, cut)
            self.decision_cuts[population, label, cut, "same record"] += 1
        authority_rolled = replace(appended, container=replace(appended.container, phase_intent=None))
        decision = classify(authority_rolled)
        check((decision.outcome, decision.reason) == (p.Outcome.HOLD, "phase_intent_missing_after_append"),
              "a raw decision survives rollback of the authority document", authority_rolled)
        assert_rollback_refuses(authority_rolled)
        self.decision_cuts[population, label, "authority rollback after append", decision.reason] += 1

    def policy_rollbacks(self, state, earlier):
        for order, sources in POLICY_ORDERS.items():
            observed = state
            before_witnesses = []
            for serial, source in enumerate(sources, 1):
                before = (supervisor_sample(observed, f"supervisor-{serial}") if source == "supervisor"
                          else p.sampled_policy_violation(observed))
                before_witnesses.append(before)
                decision = classify(before)
                check(decision.step is not None and decision.step.operation == p.Operation.RECORD_POLICY_WITNESS,
                      "sampled policy witness append", before, order)
                observed = assert_edge(before, decision.step)
                if source == "supervisor":
                    observed = act(observed, p.Action.PROJECT_POLICY)
                while observed.policy_uncertain:
                    observed = assert_edge(observed, classify(observed).step)
                witness = observed.policy_log.records[-1]
                check(witness.digest in observed.policy_projected
                      and "ledger_rollback" not in _HOLD_CAUSES.get(classify(observed).reason, ()),
                      "authorized policy receipt preserves classification", observed, order)
            self.injected_states[order] += 1
            for before in (*earlier, *before_witnesses):
                outcome, reason = check_rollback(observed, before)
                check((outcome, reason) == ("peer-detected", "projected_policy_witness_missing"),
                      "policy hold identifies lost projected witness", observed, order)
                self.injected_rollbacks[order, outcome, reason] += 1

    def run(self, start):
        nodes = [(start, None, "initial")]
        earlier_documents = [()]
        index = {start: 0}
        for state, parent, via in nodes:
            here = index[state]
            decision = classify(state)
            if start.resume_interrupted_nonce_registration:
                sweep_proof_substitutions(state, self.proof_sweep)
            self.probe(state, decision, depth=1, origin="principal")
            if phase(state) and phase(state).kind == "selected" and closed_roles(state) == set(p.PROFILE_SCRATCH):
                order = tuple(row.data[0] if row.kind == "scratch_paths_removed" else "image"
                              for row in facts(state) if row.kind in ("scratch_paths_removed", "image_retired"))
                if len(order) == 4:
                    self.schedules.add(order)
            edges = []
            if decision.step is not None:
                step = decision.step
                edges.append((f"{step.actor.value}/{step.operation.value}" +
                              (f"/{step.role}" if step.role else ""), self.continuation(state, decision)))
            edges.extend(command_edges(state, self.counts, principal=True))
            if (fact(state, "original_retention_settled") and not fact(state, "exchange")
                    and decision.reason == "awaiting_exact_gate_c_slot_move"):
                edges.append(("environment/observed_slot_move", swap(state)))
            for name, after in edges:
                if after not in index:
                    index[after] = len(nodes)
                    nodes.append((after, here, name))
                    versions = earlier_documents[here]
                    if (after.ledger, after.policy_log) != (state.ledger, state.policy_log):
                        versions = (*versions, here)
                    earlier_documents.append(versions)
            ancestor = parent
            previous = None
            while ancestor is not None:
                older, ancestor, _ = nodes[ancestor]
                if older.container not in (start.container, state.container):
                    previous = older.container
                    break
            if here == 12:
                check(decision.step is not None and decision.step.operation == p.Operation.BEGIN_NONCE_REGISTRATION
                      and decision.step.role == "live", "round 7 state 12 / I60 prefix", state)
            earlier = tuple(nodes[cut][0] for cut in earlier_documents[here])
            if via == "supervisor/append_phase_intent":
                pending, intent_parent, _ = nodes[parent]
                check(replace(pending.container, phase_intent=None) == nodes[intent_parent][0].container,
                      "authority rollback restores the pre-intent document", pending)
                self.phase_decision_cuts(pending, state, population="principal")
            reader = fact(state, "reader_authorized")
            if reader and not fact(state, "image_retired"):
                for site in CAPTURE_SITES:
                    self.trace_rollbacks(state, decision, earlier, reader, site,
                                         "capture_residue_without_authorization")
            write = fact(state, "migration_write")
            if write:
                self.trace_rollbacks(state, decision, earlier, write, "target write",
                                     "migration_write_without_authorization")
            self.unknown_write_rollbacks(state, decision, earlier, write, here)
            if (state.enrollment is not None and state.enrollment.status == "active"
                    and any(slot.mapping is not None for slot in state.scratches)):
                if self.policy_eligible % POLICY_SAMPLE_STRIDE == 0:
                    self.policy_rollbacks(state, earlier)
                self.policy_eligible += 1
            incidents = self.incidents(state, decision, start.container, previous)
            rollback_results = Counter()
            for before in earlier:
                outcome, reason = check_rollback(state, before)
                self.rollbacks[outcome, reason] += 1
                rollback_results[outcome] += 1
            self.counts["lone ledger rollback placements"] += len(earlier_documents[here])
            if self.out:
                desc = (f"{decision.step.actor.value}/{decision.step.operation.value}"
                        + (f"/{decision.step.role}" if decision.step.role else "")
                        if decision.step else decision.outcome.value)
                self.out.write(f"| {here} | {parent if parent is not None else '-'} | {via} | "
                               f"{desc} | {decision.reason} | {serves(state)} | {incidents} | "
                               + ", ".join(f"{kind} {count}" for kind, count in sorted(rollback_results.items()))
                               + " |\n")
        self.counts["principal states"] = len(nodes)
        if start.resume_interrupted_nonce_registration:
            check(self.proof_sweep["states"] == len(nodes), "proof sweep visits every principal state", start)
            print(f"round 11i full principal proof sweep {dict(self.proof_sweep)}", flush=True)
            self.counts["proof sweep principal states"] = self.proof_sweep["states"]
        # Round 11b principal parents, including both rescindable prefixes of
        # the second preparation, whose RESCIND edges the schedule omits.
        check(self.absence_admissions == {
            p.Action.ABANDON: [96, 98, 102, 106, 109, 115, 123, 134],
            p.Action.START: [106, 134],
            p.Action.WRITE: [161, 280],
            p.Action.RESCIND: [4, 5, 11, 13],
        }, "positive absence preserves Round 11b command admissions", start, self.absence_admissions)
        check(sum(self.rollbacks.values()) == self.counts["lone ledger rollback placements"],
              "every rollback classified", start)
        check(all(self.injected_states[site] and any(
            kind == site and outcome == "trace-detected" for kind, outcome, _ in self.injected_rollbacks
        ) for site in (*CAPTURE_SITES, "target write"))
              and all(self.injected_states[order] == len(range(0, self.policy_eligible, POLICY_SAMPLE_STRIDE))
                      > 0 for order in POLICY_ORDERS),
              "each trace site and policy order exercised", start)
        check(self.counts["principal restart placements"] == len(nodes), "restart at every principal state", start)
        expected_decisions = {p.Phase.STARTED: 2, p.Check.ABANDON: 8, p.Check.FORWARD: 2, p.Check.CORRECTED: 2}
        check(Counter({(label, cut): count for (population, label, cut, _), count in self.decision_cuts.items()
                       if population == "principal"}) ==
              Counter({(label, cut): count for label, count in expected_decisions.items() for cut in (
                  "crash after intent", "ledger rollback after append", "authority rollback after append")}),
              "each intent decision and cut exercised after each preparation lineage", start)
        for population in ("incident", "first-command suffix"):
            check(any(key[0] == population for key in self.decision_cuts),
                  "decision cuts reached in each non-principal sweep", start, population)
        check(len(self.schedules) == 24, "every role order and image slot", start)
        self.counts["role orders with image placement"] = len(self.schedules)
        self.counts["endpoint/depth/cause tuples including principal"] = len(self.incident_commands)
        self.counts["distinct endpoint/cause pairs including principal"] = len(self.exit_checks)
        return self

    def summarize(self):
        if self.out:
            self.out.write("\n| Incident | Recovery path | Commands admitted on first visit to endpoint |\n"
                           "|---|---|---|\n")
            for (path, commands), identifier in self.groups.items():
                self.out.write(f"| I{identifier} | {' → '.join(path)} | {', '.join(commands) or '—'} |\n")
            self.out.write("\n" + ", ".join(f"{key} {value:,}" for key, value in self.counts.items()) + ".\n\n")
            self.out.write("| Hold exception | Kind | Endpoint visits | Rationale |\n"
                           "|---|---|---:|---|\n")
            for (reason, kind), count in sorted(self.exceptions.items()):
                rationale = (TERMINAL_HOLDS if kind == "terminal" else EVIDENCE_LOSS_HOLDS)[reason]
                self.out.write(f"| {reason} | {kind} | {count} | {rationale} |\n")
            self.out.write("\n| Exit target reason | Witness visits |\n|---|---:|\n")
            for reason, count in sorted(self.exit_targets.items()):
                self.out.write(f"| {reason} | {count} |\n")
            self.out.write("\n| Fault-free interruption | Terminal reason | Direct outcomes | Exit-target visits |\n"
                           "|---|---|---:|---:|\n")
            for label, reason in sorted(self.clean_terminal_endpoints.keys() | self.clean_terminal_targets.keys()):
                self.out.write(f"| {label} | {reason} | {self.clean_terminal_endpoints[label, reason]} | "
                               f"{self.clean_terminal_targets[label, reason]} |\n")
            self.out.write("\n| Lone rollback result | Reason | Placements |\n|---|---|---:|\n")
            for (kind, reason), count in sorted(self.rollbacks.items()):
                self.out.write(f"| {kind} | {reason} | {count} |\n")
            self.out.write("\n")
            self.out.write("## Injected observations and decision cuts\n\n"
                           "The supervisor replaces one document containing both chains and their tails. "
                           "The added sweeps overlay a capture observation through the pre-retirement "
                           "prefix, present and unknown target observations at states carrying WRITE, and four policy "
                           f"orders at every {POLICY_SAMPLE_STRIDE}th eligible state, starting at the first. "
                           "Unknown is also checked at each principal state without WRITE. "
                           "Each rollback hold in these sweeps refuses owner and supervisor commands and ordinary serving. "
                           "The following counts cover the owner-selected profile.\n\n")
            self.out.write("| Observation or order | Injected states |\n|---|---:|\n")
            for setting, count in sorted(self.injected_states.items()):
                self.out.write(f"| {setting} | {count} |\n")
            self.out.write("\n| Observation or order | Result | Reason | Placements |\n|---|---|---|---:|\n")
            for (setting, kind, reason), count in sorted(self.injected_rollbacks.items()):
                self.out.write(f"| {setting} | {kind} | {reason} | {count} |\n")
            self.out.write("\n| Population | Decision | Cut | Result | Placements |\n|---|---|---|---|---:|\n")
            for (population, decision, cut, result), count in sorted(self.decision_cuts.items()):
                self.out.write(f"| {population} | {decision} | {cut} | {result} | {count} |\n")
            self.out.write("\n## Round 11b repairs\n\n"
                           "These are the changed principal rows under the **unknown target write** overlay. "
                           "The numbered principal schedule uses the explicit no-write observation. "
                           "Each decision triple gives outcome, reason and may serve.\n\n"
                           "| Round 11 | Round 11b | Count | State numbers |\n|---|---|---:|---|\n")
            for (old, new), ordinals in sorted(self.unknown_decision_changes.items()):
                self.out.write(f"| {' / '.join(map(str, old))} | {' / '.join(map(str, new))} | "
                               f"{len(ordinals)} | {', '.join(ordinal_ranges(ordinals))} |\n")
            self.out.write("\n## Round 11c repairs\n\n"
                           "The numbered rows and the unknown overlay's reconcile and serving results "
                           "are unchanged from 11b. The admission sweep calls `begin` with each observation "
                           "at every principal row, including the second preparation's pre-barrier prefixes "
                           "where the schedule omits RESCIND edges. Only RESCIND changes under unknown.\n\n"
                           "| Command | 11b and 11c admitted with `()` | 11b admitted with unknown | "
                           "11c admitted with unknown |\n|---|---|---|---|\n")
            for action, ordinals in self.absence_admissions.items():
                admitted = ", ".join(ordinal_ranges(ordinals))
                self.out.write(f"| `{action.name}` | {admitted} | "
                               f"{admitted if action == p.Action.RESCIND else '—'} | — |\n")
            self.out.write("\n## Round 11d repairs\n\n"
                           "The numbered principal schedule and its ordinary-serving results use `()`. "
                           "All four absence-dependent command sweeps retain their 11c results. "
                           "Each principal row also compares the admitted owner command scopes under `()` and unknown. "
                           "No owner command changes admission between the two observations. The counts below "
                           "include each admitted role or generation scope separately. Separate focused incident "
                           "trajectories cover policy projection, enrolled boot and unavailable-scratch disposition.\n\n"
                           "| Explicit owner command | Admitted scopes with either observation |\n|---|---:|\n")
            for action in p.Action:
                if action.value in OWNER_ACTIONS:
                    self.out.write(f"| `{action.name}` | {self.owner_admitted[action]} |\n")
            self.out.write("\nForward and corrected intents already carry WRITE authorization. Their exact "
                           "append and authority projection can resume with their existing proofs. "
                           "They grant no ordinary serving.\n\n"
                           "| Unknown overlay in 11c | Unknown overlay in 11d | Count | State numbers |\n"
                           "|---|---|---:|---|\n")
            for (old, new), ordinals in sorted(self.round_11d_decision_changes.items()):
                self.out.write(f"| {' / '.join(map(str, old))} | {' / '.join(map(str, new))} | "
                               f"{len(ordinals)} | {', '.join(ordinal_ranges(ordinals))} |\n")
            self.out.write("\n## Round 11g repairs\n\n"
                           f"The recorded proof substitution sweep visits all {self.proof_sweep['states']:,} "
                           "numbered states under shared and exclusive lifecycle acquisition. "
                           "The sweep tests reconcile, serving and explicit commands and retries "
                           "matching planned effects with the substituted proof at apply. "
                           "The round 11 evidence lists the unrecorded checks and recovery cuts.\n")
            decision_cases = sum(count for key, count in self.proof_sweep.items()
                                 if isinstance(key, tuple) and key[0] == "conflict decision")
            apply_cases = sum(count for key, count in self.proof_sweep.items()
                              if isinstance(key, tuple) and key[0] == "conflict apply")
            self.out.write("\n## Round 11h repairs\n\n"
                           f"The conflict pass refuses {decision_cases:,} decision and {apply_cases:,} saved-effect "
                           "cases on the same principal schedule. Each case keeps the matching attestation and "
                           "adds a distinct digest for its scope. Both input orders are tested. RELEASE and REMOVE "
                           "also refuse when the requested scope disagrees with the recorded allocation or "
                           "generation. The round 11 evidence records the focused cuts and mutant results.\n")
            self.out.write("\n## Round 11i repairs\n\n"
                           "Recorded identities are selected within the proof's attempt. "
                           "Pending rescission uses its own attempt even when the effective phase is "
                           "the preceding release. On second-attempt routes the substitution sweep "
                           "uses the first-attempt fixture digest.\n")
            self.out.write("\n| Executable | SHA-256 |\n|---|---|\n")
            for path in (Path(p.__file__), Path(__file__), Path(__file__).with_name("test_gateb_host.py")):
                self.out.write(f"| `{path.name}` | `{sha256(path.read_bytes()).hexdigest()}` |\n")


class TestGateBProtocol(unittest.TestCase):
    def assert_refused(self, state, *actions, role=None, generation=None, omit=None):
        for action in actions:
            try:
                plan(state, action, role, generation=generation, omit=omit)
            except p.Refused:
                continue
            self.fail(f"{action.value} accepted with omitted proof {omit} at {classify(state).reason}")

    def test_lone_rollback_external_traces(self):
        prepared = prepare(enroll(owner_selected()))
        inventory = act(prepared, p.Action.INVENTORY)
        reader = act(inventory, p.Action.READER)
        attempt = phase(prepared).attempt
        self.assertEqual(check_rollback(reader, prepared)[0], "crash-equivalent")
        for site in ("sealed", ".partial", "working", "scratch:decompress"):
            with self.subTest(site=site):
                if site in p.PROFILE_SCRATCH:
                    observed = p._put_slot(reader, replace(
                        p._slot(reader, site), capture_staging=(attempt,)))
                else:
                    observed = replace(reader, container=replace(
                        reader.container, capture_residue=((attempt, site),)))
                self.assertEqual(classify(observed).outcome, p.Outcome.PROCEED)
                for cut in (prepared, inventory):
                    self.assertEqual(check_rollback(observed, cut),
                                     ("trace-detected", "capture_residue_without_authorization"))
                    rolled = p.rollback_ledger_document(observed, ledger=cut.ledger, policy_log=cut.policy_log)
                    self.assert_refused(rolled, p.Action.INVENTORY, p.Action.READER, p.Action.ABANDON)
                verified = act(observed, p.Action.IMAGE)
                self.assertEqual(check_rollback(verified, observed)[0], "crash-equivalent")

        started = settle(act(act(reader, p.Action.IMAGE), p.Action.START))
        write = act(started, p.Action.WRITE)
        self.assertEqual(check_rollback(write, started)[0], "crash-equivalent")
        written = replace(write, container=replace(write.container, migration_writes=(attempt,)))
        self.assertEqual(check_rollback(written, started),
                         ("trace-detected", "migration_write_without_authorization"))
        rolled = p.rollback_ledger_document(written, ledger=started.ledger, policy_log=started.policy_log)
        self.assert_refused(rolled, p.Action.WRITE, p.Action.FORWARD)

    def test_recorded_proof_substitution_sweep(self):
        self.assertEqual(set(p.Check.__members__), set(UNRECORDED_CHECKS)
                         | set(RECORDED_CHECKS_BY_ROW.values()) | {"FORWARD", "CORRECTED"})
        counts = Counter()
        for state in dict.fromkeys(proof_sweep_paths()):
            sweep_proof_substitutions(state, counts)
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
        self.assertEqual({key[1] for key in counts if isinstance(key, tuple) and key[0] == "conflict decision"},
                         set(p.Check.__members__) - {"POLICY"})
        print(f"round 11i representative proof sweep {dict(counts)}", flush=True)

    def test_recorded_proofs_recover_after_crash_and_restart(self):
        required = {
            "activate_enrollment", "project_migration_started_authority",
            "project_retained_original_intent", "settle_retained_original_intent",
            "settle_released", "clear_released_journal", "clear_released_stage_marker",
        }
        witnessed = Counter()
        for state in dict.fromkeys(proof_sweep_paths()):
            step = classify(state).step
            if step is None:
                continue
            operation = step.operation.value
            if operation not in required and not (
                operation == "append_phase_intent" and state.container.phase_intent.kind == p.Phase.STARTED
            ):
                continue
            for event, replay in (("crash", p.process_crash(state)), ("restart", p.host_restart(state, 1))):
                for _ in range(EXIT_RECONCILIATION):
                    current = classify(replay).step
                    if current is not None:
                        replay = assert_edge(replay, current)
                        if current.operation == step.operation:
                            witnessed[event, operation] += 1
                            break
                    else:
                        # Restart closes the old scratch mappings. Retention
                        # still needs the separately authorized dispositions.
                        disposition = next((command for command in planned_commands(replay)
                                            if command.operation == p.Operation.OWNER_DISPOSES_UNAVAILABLE_SCRATCH),
                                           None)
                        if disposition is None:
                            break
                        replay = assert_edge(replay, disposition)
                else:
                    self.fail(f"replay exceeded the reconciliation bound at {event}/{operation}")
                self.assertIsNotNone(current, f"{event}/{operation} ended at {classify(replay).reason}")
                self.assertEqual(current.operation, step.operation, event)
        for event in ("crash", "restart"):
            self.assertEqual({operation for found, operation in witnessed if found == event},
                             required | {"append_phase_intent"})
        print(f"round 11g matching-proof recovery {dict(witnessed)}", flush=True)

    def test_phase_intent_exact_tail_and_current_proof(self):
        prepared = prepare(enroll(owner_selected()))
        for action in (p.Action.INVENTORY, p.Action.READER):
            prepared = act(prepared, action)
        imaged = act(prepared, p.Action.IMAGE)
        for action, before in ((p.Action.START, imaged), (p.Action.ABANDON, imaged)):
            with self.subTest(action=action):
                pending = act(before, action)
                intent = pending.container.phase_intent
                self.assertEqual(intent.previous, before.ledger.tail)
                self.assertEqual(phase(pending), phase(before))
                crashed = p.process_crash(pending)
                needed = p.CHECKS[action]
                incomplete = evidence(crashed, omit=needed)
                decision = p.reconcile(crashed, incomplete)
                self.assertEqual((decision.outcome, decision.reason),
                                 (p.Outcome.HOLD, "phase_intent_revalidation_required"))
                self.assert_refused(crashed, *PHASE_COMMANDS)
                append = classify(crashed).step
                with self.assertRaisesRegex(p.Refused, "phase_intent_revalidation_required"):
                    p.apply(crashed, append, actor=p.Actor.SUPERVISOR, evidence=incomplete)
                self.assertEqual(rows(assert_edge(crashed, append))[-1], intent)
                old = p.rollback_ledger_document(pending, ledger=prepared.ledger, policy_log=prepared.policy_log)
                self.assertEqual(classify(old).reason, "phase_intent_prefix_unproved")
                assert_rollback_refuses(old)
        self.assertEqual(phase(append_decision(imaged, p.Action.ABANDON)).data[0], p.Check.ABANDON)

    def test_phase_intent_selection_proof_identity(self):
        pending = p.process_crash(act(prepare(enroll(owner_selected())), p.Action.ABANDON))
        current = evidence(pending)
        different = "f" * 64
        self.assertNotEqual(different, pending.container.phase_intent.data[-1])
        changed = replace(current, attestations=tuple(
            replace(item, digest=different) if item.check == p.Check.ABANDON else item
            for item in current.attestations))
        self.assertEqual(p._proof(pending, changed, p.Check.ABANDON, attempt=phase(pending).attempt), different)
        step = p.reconcile(pending, current).step
        self.assertEqual(step.operation, p.Operation.APPEND_PHASE_INTENT)
        decision = p.reconcile(pending, changed)
        self.assertEqual((decision.outcome, decision.reason),
                         (p.Outcome.HOLD, "phase_intent_revalidation_required"))
        with self.assertRaisesRegex(p.Refused, "phase_intent_revalidation_required"):
            p.apply(pending, step, actor=p.Actor.SUPERVISOR, evidence=changed)

    def test_abandon_proof_at_append_and_projection(self):
        selected = select(enroll(owner_selected()))
        earlier = phase(selected)
        for role in p.PROFILE_SCRATCH:
            selected = complete_role(selected, role)
        prepared = prepare(release(selected))
        actor = p.Actor.SUPERVISOR
        check = p.Check.ABANDON
        digest = "c" * 64
        current = with_proof_digest(evidence(prepared), check, digest)
        for wrong_attempt in (None, earlier.attempt):
            replay = replace(current, attestations=tuple(
                replace(item, attempt=wrong_attempt) if item.check == check else item
                for item in current.attestations))
            with self.assertRaisesRegex(p.Refused, "current_proof_required"):
                p.begin(prepared, p.Action.ABANDON, replay, actor=actor)
        publish = p.begin(prepared, p.Action.ABANDON, current, actor=actor)
        observed = p.apply(prepared, publish, actor=actor, evidence=current)
        intent = observed.container.phase_intent
        self.assertEqual(intent.attempt, earlier.attempt + 1)
        self.assertEqual(intent.data[-1], digest)
        self.assertNotEqual(earlier.data[-1], digest)
        for operation, reason in (
            (p.Operation.APPEND_PHASE_INTENT, "phase_intent_revalidation_required"),
            (p.Operation.PROJECT_SELECTED_AUTHORITY, "selection_revalidation_required"),
        ):
            current = with_proof_digest(evidence(observed), check, digest)
            plan = p.reconcile(observed, current)
            self.assertEqual((plan.outcome, plan.reason), (p.Outcome.CONTINUE, operation.value))
            self.assertEqual(plan.step.operation, operation)
            unknown = observe_trace(observed, None, "unknown target write")
            for variant, candidate in (
                ("matching", current),
                ("different", with_proof_digest(current, check, "f" * 64)),
                ("earlier attempt digest", with_proof_digest(current, check, earlier.data[-1])),
                ("same digest, earlier attempt", replace(current, attestations=tuple(
                    replace(item, attempt=earlier.attempt) if item.check == check else item
                    for item in current.attestations))),
                ("same digest, no attempt", replace(current, attestations=tuple(
                    replace(item, attempt=None) if item.check == check else item
                    for item in current.attestations))),
                ("omitted", evidence(observed, omit=check)),
            ):
                case = f"{operation.value}/{variant}"
                if variant != "matching":
                    decision = p.reconcile(observed, candidate)
                    self.assertEqual((decision.outcome, decision.reason, decision.step),
                                     (p.Outcome.HOLD, reason, None), case)
                    with self.assertRaisesRegex(p.Refused, reason, msg=case):
                        p.apply(observed, plan.step, actor=actor, evidence=candidate)
                decision = p.reconcile(unknown, replace(candidate, state=unknown))
                self.assertEqual((decision.outcome, decision.reason, decision.step),
                                 (p.Outcome.HOLD, "migration_write_observation_unknown", None), case)
                with self.assertRaisesRegex(p.Refused, "stale_step", msg=case):
                    p.apply(unknown, plan.step, actor=actor, evidence=replace(candidate, state=unknown))
            self.assertFalse(p.may_serve(observed, current))
            self.assertFalse(p.may_serve(unknown, replace(current, state=unknown)))
            observed = p.apply(observed, plan.step, actor=actor, evidence=current)
            self.assertEqual(rows(observed)[-1], intent)
        self.assertIsNone(observed.container.phase_intent)
        self.assertEqual(observed.container.authority, intent.digest)
        self.assertFalse(serves(settle(observed)))

    def test_begin_records_scoped_selection_proof(self):
        forward = forward_ready(enroll(owner_selected()))
        retained = settle(act(forward, p.Action.RETAIN_ORIGINAL))
        corrected = settle(act(swap(retained), p.Action.EXCHANGE))
        recorded = {}
        expected = {}
        for state, action, check in ((forward, p.Action.FORWARD, p.Check.FORWARD),
                                     (corrected, p.Action.CORRECTED, p.Check.CORRECTED)):
            current = with_proof_digest(evidence(state), check, "unscoped-" + check.value)
            scoped, = (item for item in current.attestations if item.check is check and item.selection is not None)
            unscoped = p._proof(state, current, check)
            self.assertNotEqual(scoped.digest, unscoped)
            intent = p.begin(state, action, current, actor=p.Actor.SUPERVISOR).after.container.phase_intent
            recorded[action.name] = intent.data[-1]
            expected[action.name] = scoped.digest
        self.assertEqual(recorded, expected)

    def test_release_and_terminal_projection_proof_identity(self):
        state = select(enroll(owner_selected()))
        for role in p.PROFILE_SCRATCH:
            state = complete_role(state, role)
        for action in (p.Action.RETIRE_IMAGE, p.Action.SEAL, p.Action.ACCOUNT):
            state = settle(act(state, action))
        for action, operation, actor, lock, reason, digest_index in (
            (p.Action.RELEASE, p.Operation.PROJECT_RELEASED_AUTHORITY, p.Actor.SUPERVISOR,
             p.LockMode.SHARED, "release_revalidation_required", -2),
            (p.Action.DEENROLL, p.Operation.MARK_ENROLLMENT_TERMINAL, p.Actor.OWNER_TOOL,
             p.LockMode.EXCLUSIVE, "de_enrollment_proof_required", -1),
        ):
            state = act(state, action)
            row = phase(state)
            check = p.CHECKS[action]
            current = evidence(state, lock=lock)
            proof, = (item for item in current.attestations if item.check is check)
            self.assertEqual(proof.digest, row.data[digest_index])
            plan = p.reconcile(state, current)
            self.assertEqual(plan.step.operation, operation)
            for candidate in (with_proof_digest(current, check, "f" * 64), evidence(state, omit=check, lock=lock)):
                decision = p.reconcile(state, candidate)
                self.assertEqual((decision.outcome, decision.reason, decision.step),
                                 (p.Outcome.HOLD, reason, None), operation.value)
                with self.assertRaisesRegex(p.Refused, reason, msg=operation.value):
                    p.apply(state, plan.step, actor=actor, evidence=candidate)
            projected = p.apply(state, plan.step, actor=actor, evidence=current)
            if action == p.Action.RELEASE:
                self.assertEqual(projected.container.authority, row.digest)
                state = settle(projected)
                settled = evidence(state)
                self.assertTrue(p.may_serve(state, settled))
                duplicate = replace(settled, attestations=(*settled.attestations, proof))
                self.assertTrue(p.may_serve(state, duplicate))
                for candidate in with_conflicting_proof(settled, proof):
                    decision = p.reconcile(state, candidate)
                    self.assertEqual((decision.outcome, decision.reason, decision.step),
                                     (p.Outcome.HOLD, "conflicting_attestations", None))
                    self.assertFalse(p.may_serve(state, candidate))
                    with self.assertRaisesRegex(p.Refused, "^conflicting_attestations$"):
                        p.begin(state, p.Action.ADMIT, candidate, actor=p.Actor.SUPERVISOR)
            else:
                self.assertEqual(projected.enrollment.status, "terminal")

    def test_recorded_proof_scope_mismatch(self):
        selected = select(enroll(owner_selected()))
        role = p.PROFILE_SCRATCH[0]
        removed = act(selected, p.Action.REMOVE_PATHS, role)
        number = fact(removed, "scratch_paths_removed", role).data[1]

        for role_to_close in p.PROFILE_SCRATCH:
            selected = complete_role(selected, role_to_close)
        released = release(selected)
        allocation = phase(released).data[-1]
        for state, kind, scope, mismatch in (
            (removed, p.Check.REMOVE, dict(role=role, generation=number),
             dict(role=role, generation=number + 1)),
            (released, p.Check.RELEASE, dict(allocation=allocation), dict(allocation=("other",))),
        ):
            current = evidence(state)
            proof, = (item for item in current.attestations if item.check is kind
                      and all(getattr(item, field) == value for field, value in scope.items()))
            self.assertEqual(p._checked_proof(state, current, kind, **scope), proof.digest)
            wrong = replace(proof, **mismatch)
            candidate = replace(current, attestations=(*current.attestations, wrong))
            # The PREPARED binding rules prevent this scope at the public
            # callers. Exercise the guard with current evidence for it anyway.
            self.assertEqual(p._proof(state, candidate, kind, **mismatch), proof.digest)
            with self.assertRaisesRegex(p.Refused, "^recorded_proof_scope_mismatch$", msg=kind.name):
                p._checked_proof(state, candidate, kind, **mismatch)

    def test_recorded_proof_attempt_scope(self):
        first = select(enroll(owner_selected()))
        selected = phase(first)
        first_digest = selected.data[-1]
        for role in p.PROFILE_SCRATCH:
            first = complete_role(first, role)
        released = release(first)
        second = act(released, p.Action.PREPARE)
        attempt = phase(second).attempt
        second = assert_edge(second, classify(second).step)  # L+J, before authority.
        next_digest = fixture_digest(p.Check.ABANDON, attempt)
        self.assertEqual(p._checked_proof(second, evidence(second), p.Check.ABANDON), next_digest,
                         "the previous attempt's row must not gate first recording")
        rescinded = act(second, p.Action.RESCIND)
        rescission = rows(rescinded)[-1]
        self.assertEqual((rescission.kind, rescission.attempt), ("rescission", attempt))
        self.assertEqual(phase(rescinded), phase(released))
        current = evidence(rescinded)
        proof, = (item for item in current.attestations if item.check == p.Check.ABANDON)
        self.assertEqual((proof.attempt, proof.digest), (attempt, rescission.data[-1]))
        self.assertNotEqual(proof.digest, first_digest)
        replay = with_proof_digest(current, p.Check.ABANDON, first_digest)
        self.assertEqual(p._proof(rescinded, replay, p.Check.ABANDON, attempt=attempt), first_digest)
        self.assertEqual(p._checked_proof(rescinded, replay, p.Check.ABANDON), "")
        self.assertEqual(p._checked_proof(rescinded, current, p.Check.ABANDON), proof.digest)
        self.assertEqual(p.reconcile(rescinded, current).step.operation, p.Operation.CLEAR_RESCINDED_JOURNAL)
        self.assertEqual(p.reconcile(rescinded, current), p.reconcile(rescinded, replay))
        self.assertFalse(p.may_serve(rescinded, current))
        self.assertFalse(p.may_serve(rescinded, replay))

        # Isolate the lookup for every recorded attempt check, including
        # rows that cannot occur together in a lawful lifecycle.
        prepared = act(enroll(owner_selected()), p.Action.PREPARE)
        preparation = phase(prepared)
        _, bindings = preparation.data
        role = p.PROFILE_SCRATCH[0]
        binding = next(item for item in bindings if item.role == "live")
        allocation = aid(binding)
        marker = object()
        cases = (
            ("ABANDON", "selected", (p.Check.ABANDON.value, "live", preparation.digest, marker), {}),
            ("FORWARD", "selected", (p.Check.FORWARD.value, "live", preparation.digest, marker), {}),
            ("CORRECTED", "selected", (p.Check.CORRECTED.value, "stage", preparation.digest, marker), {}),
            ("IMAGE", "image", (marker,), {}),
            ("READER", "reader_authorized", (preparation.digest, marker), {}),
            ("WRITE", "migration_write", (preparation.digest, marker), {}),
            ("RETAIN", "retain_original", (preparation.digest, marker), {}),
            ("EXCHANGE", "exchange", (preparation.digest, (), marker), {}),
            ("IMAGE_GONE", "image_retired", (preparation.digest, marker), {}),
            ("REMOVE", "scratch_paths_removed", (role, 1, preparation.digest, marker, "fs"),
             dict(role=role, generation=1)),
            ("DISPOSE", "owner_disposition", (role, 1, True, "", "mapping-unavailable", "incident", marker),
             dict(role=role, generation=1, incident="incident")),
            ("ACCOUNT", "accounted", ("mode", preparation.digest, marker), {}),
            ("RELEASE", "released", (preparation.digest, marker, allocation), dict(allocation=allocation)),
            ("TERMINAL", "de_enrolled", (preparation.digest, marker), {}),
            ("REREGISTER", "re_registration", (preparation.digest, bindings, marker), {}),
        )
        self.assertEqual({name for name, *_ in cases}, ATTEMPT_PROOF_CHECKS - {"FORENSIC_GUARD"})
        for name, kind, data, scope in cases:
            check_type = p.Check[name]
            first_digest = fixture_digest(check_type, 1)
            second_digest = fixture_digest(check_type, 2)
            earlier = p._append(prepared, kind, 1, *(first_digest if item is marker else item for item in data))
            later = p._append(earlier, "prepared", 2, *preparation.data)
            current = p._append(later, kind, 2, *(second_digest if item is marker else item for item in data))
            scope = dict(dict(role=None, generation=None, incident="", allocation=None), **scope)
            self.assertNotEqual(first_digest, second_digest, name)
            self.assertIsNone(p._recorded_proof(later, check_type, **scope), f"{name}: borrowed attempt 1 row")
            self.assertEqual(p._recorded_proof(current, check_type, attempt=1, **scope), first_digest, name)
            self.assertEqual(p._recorded_proof(current, check_type, attempt=2, **scope), second_digest, name)

        stale_intent = act(prepare(enroll(owner_selected())), p.Action.ABANDON).container.phase_intent
        wrong_attempt = replace(second, container=replace(second.container, phase_intent=stale_intent))
        self.assertIsNone(p._recorded_proof(wrong_attempt, p.Check.ABANDON, None, None, "", None,
                                            attempt=attempt))

        bound = p._append(prepared, "prepared", 2, *preparation.data)
        dispositions = ((2, role, 1, True, "", "mapping-unavailable", "incident", "current"),
                        (1, role, 1, True, "", "mapping-unavailable", "incident", "previous"),
                        (0, role, 1, True, "", "mapping-unavailable", "incident", "unbound"),
                        (0, role, 2, True, "", "mapping-unavailable", "incident", "other generation"))
        bound = replace(bound, owner_dispositions=dispositions)
        self.assertEqual(p._recorded_proof(bound, p.Check.DISPOSE, role, 1, "incident", None), "current")
        self.assertEqual(p._recorded_proof(bound, p.Check.DISPOSE, role, 2, "incident", None), "other generation")

    def test_written_selection_proofs_at_append_and_projection(self, *, probe=None):
        written = forward_ready(enroll(owner_selected()))
        retained = settle(act(written, p.Action.RETAIN_ORIGINAL))
        corrected = settle(act(swap(retained), p.Action.EXCHANGE))
        for before, action in ((written, p.Action.FORWARD), (corrected, p.Action.CORRECTED)):
            result_check = p.CHECKS[action]
            if probe is None:
                current = evidence(before)
                scoped, = (item for item in current.attestations
                           if item.check is result_check and item.selection is not None)
                for candidate in with_conflicting_proof(current, scoped):
                    with self.assertRaisesRegex(p.Refused, "^conflicting_attestations$"):
                        p.begin(before, action, candidate, actor=p.Actor.SUPERVISOR)
            for observation in ("no target write", "unknown target write"):
                if probe and (action, observation) != probe[:2]:
                    continue
                pending = observe_trace(act(before, action), None, observation)
                append = p.Operation.APPEND_PHASE_INTENT
                projection = p.Operation.PROJECT_SELECTED_AUTHORITY
                if probe is None or probe[2] == append:
                    appended = self.check_written_selection_cut(
                        pending, action, observation, append, "phase_intent_revalidation_required")
                else:
                    appended = assert_edge(pending, classify(pending).step)
                self.assertEqual(rows(appended)[-1], pending.container.phase_intent)
                if probe and probe[2] == append:
                    continue
                projected = self.check_written_selection_cut(
                    appended, action, observation, projection, "selection_revalidation_required")
                self.assertIsNone(projected.container.phase_intent)
                self.assertEqual(projected.container.authority, phase(appended).digest)
                self.assertFalse(serves(settle(projected)))
                self.assertEqual(phase(projected).data[0], result_check)

    def check_written_selection_cut(self, state, action, observation, operation, reason):
        current = evidence(state)
        result_check = p.CHECKS[action]
        intent = state.container.phase_intent
        binding = next(item for item in fact(state, "prepared").data[1] if item.role == intent.data[1])
        scope = p.SelectionScope(intent.attempt, fact(state, "migration_write").digest, aid(binding))
        checks = ((result_check, p.Check.EXCHANGE, p.Check.RETAIN, p.Check.FORENSIC_GUARD)
                  if action == p.Action.CORRECTED else (result_check,))
        plan = p.reconcile(state, current)
        self.assertEqual((plan.outcome, plan.reason), (p.Outcome.CONTINUE, operation.value))
        self.assertEqual(plan.step.operation, operation)
        self.assertEqual(p._proof(state, current, result_check, selection=scope), intent.data[-1])
        self.assertFalse(p.may_serve(state, current))
        for required in checks:
            attestation, = (item for item in current.attestations
                            if item.check is required and item.selection == scope)
            alternatives = (("omitted", None),
                            ("different digest", replace(attestation, digest="f" * 64)),
                            ("wrong attempt", replace(attestation, selection=replace(scope, attempt=scope.attempt + 1))),
                            ("wrong WRITE", replace(attestation, selection=replace(scope, write_digest="e" * 64))),
                            ("wrong allocation", replace(attestation, selection=replace(scope, allocation=("other",)))))
            for variant, changed in alternatives:
                case = f"{action.name}/{observation}/{operation.value}/{required.name}/{variant}"
                attestations = tuple(item for item in current.attestations if item is not attestation)
                candidate = replace(current, attestations=attestations + ((changed,) if changed else ()))
                decision = p.reconcile(state, candidate)
                if required is p.Check.FORENSIC_GUARD and variant == "different digest":
                    self.assertEqual(decision.outcome, p.Outcome.CONTINUE, case)
                else:
                    self.assertEqual((decision.outcome, decision.reason, decision.step),
                                     (p.Outcome.HOLD, reason, None), case)
                with self.assertRaisesRegex(p.Refused, reason, msg=case):
                    p.apply(state, plan.step, actor=p.Actor.SUPERVISOR, evidence=candidate)
                self.assertFalse(p.may_serve(state, candidate), case)
            duplicate = replace(current, attestations=(*current.attestations, attestation))
            self.assertEqual(p.reconcile(state, duplicate), plan)
            self.assertEqual(p.apply(state, plan.step, actor=p.Actor.SUPERVISOR, evidence=duplicate),
                             plan.step.after)
            for order, candidate in enumerate(with_conflicting_proof(current, attestation)):
                case = f"{action.name}/{observation}/{operation.value}/{required.name}/conflict order {order + 1}"
                decision = p.reconcile(state, candidate)
                self.assertEqual((decision.outcome, decision.reason, decision.step),
                                 (p.Outcome.HOLD, "conflicting_attestations", None), case)
                with self.assertRaisesRegex(p.Refused, "^conflicting_attestations$", msg=case):
                    p.apply(state, plan.step, actor=p.Actor.SUPERVISOR, evidence=candidate)
                self.assertFalse(p.may_serve(state, candidate), case)
        return assert_edge(state, plan.step)

    def test_phase_intent_refuses_bound_owner_disposition(self):
        prepared = prepare(enroll(owner_selected()))
        pending = act(prepared, p.Action.ABANDON)
        rebooted = p.host_restart(pending, 1)
        while (decision := classify(rebooted)).step is not None:
            if decision.step.operation == p.Operation.APPEND_PHASE_INTENT:
                break
            rebooted = assert_edge(rebooted, decision.step)
        self.assertIsNotNone(decision.step)
        self.assertEqual(decision.step.operation, p.Operation.APPEND_PHASE_INTENT)
        role = p.PROFILE_SCRATCH[0]
        before_intent = replace(rebooted, container=replace(rebooted.container, phase_intent=None))
        self.assertEqual(plan(before_intent, p.Action.DISPOSE, role).actor, p.Actor.OWNER_TOOL)
        with self.assertRaisesRegex(p.Refused, "protocol_not_settled"):
            plan(rebooted, p.Action.DISPOSE, role)

    def test_phase_intent_missing_after_raw_append_holds(self):
        prepared = prepare(enroll(owner_selected()))
        pending = act(prepared, p.Action.ABANDON)
        appended = assert_edge(pending, classify(pending).step)
        authority_rolled = replace(appended, container=prepared.container)
        decision = classify(authority_rolled)
        self.assertEqual((decision.outcome, decision.reason),
                         (p.Outcome.HOLD, "phase_intent_missing_after_append"))
        assert_rollback_refuses(authority_rolled)

    def test_phase_intent_older_ledger_prefix_holds(self):
        prepared = prepare(enroll(owner_selected()))
        inventory = act(prepared, p.Action.INVENTORY)
        pending = act(inventory, p.Action.ABANDON)
        rolled = p.rollback_ledger_document(pending, ledger=prepared.ledger, policy_log=prepared.policy_log)
        decision = classify(rolled)
        self.assertEqual((decision.outcome, decision.reason),
                         (p.Outcome.HOLD, "phase_intent_prefix_unproved"))
        assert_rollback_refuses(rolled)

    def test_first_write_unknown_and_positive_absence(self):
        prepared = prepare(enroll(owner_selected()))
        unknown = observe_trace(prepared, None, "unknown target write")
        self.assertEqual(classify(unknown).reason, "migration_write_observation_unknown")
        assert_rollback_refuses(unknown)
        self.assertEqual(phase(append_decision(prepared, p.Action.ABANDON)).data[0], p.Check.ABANDON)
        abandon = act(prepared, p.Action.ABANDON)
        for prefix in (abandon, assert_edge(abandon, classify(abandon).step)):
            unknown = observe_trace(prefix, None, "unknown target write")
            self.assertEqual(classify(unknown).reason, "migration_write_observation_unknown")
            assert_rollback_refuses(unknown)
        started = prepared
        for action in (p.Action.INVENTORY, p.Action.READER, p.Action.IMAGE, p.Action.START):
            started = settle(act(started, action))
        unknown = observe_trace(started, None, "unknown target write")
        self.assertEqual(classify(unknown).reason, "migration_write_observation_unknown")
        assert_rollback_refuses(unknown)
        authorized = act(started, p.Action.WRITE)
        observed = observe_trace(authorized, None, "unknown target write")
        self.assertEqual(classify(observed), classify(authorized))
        self.assertEqual(check_rollback(observed, started),
                         ("peer-detected", "migration_write_observation_unknown"))
        present = observe_trace(authorized, phase(authorized).attempt, "target write")
        self.assertEqual(check_rollback(present, started),
                         ("trace-detected", "migration_write_without_authorization"))
        pending = act(authorized, p.Action.FORWARD)
        unknown = observe_trace(pending, None, "unknown target write")
        self.assertEqual(p.reconcile(unknown, evidence(unknown, omit=p.Check.FORWARD)).reason,
                         "phase_intent_revalidation_required")
        assert_rollback_refuses(unknown)
        decision = classify(unknown)
        self.assertIsNotNone(decision.step)
        self.assertEqual(decision.step.operation, p.Operation.APPEND_PHASE_INTENT)
        appended = assert_edge(unknown, decision.step)
        self.assertEqual(rows(appended)[-1], pending.container.phase_intent)
        self.assertEqual(classify(appended).step.operation, p.Operation.PROJECT_SELECTED_AUTHORITY)
        self.assertFalse(serves(settle(appended)))

    def test_unknown_allows_policy_incident_recovery(self):
        prepared = prepare(enroll(owner_selected()))
        unknown = observe_trace(prepared, None, "unknown target write")
        incident = "supervisor-first"
        proof = p.Attestation(p.Check.POLICY, p.Actor.SUPERVISOR, "b" * 64, incident=incident)
        current = replace(evidence(unknown), attestations=(proof,), policy_sample_clean=False)
        for candidate in with_conflicting_proof(current, proof):
            with self.assertRaisesRegex(p.Refused, "^conflicting_attestations$"):
                p.sample_supervisor_policy_violation(unknown, incident, candidate)
        sampled = supervisor_sample(unknown, "supervisor-first")
        witnessed = assert_edge(sampled, classify(sampled).step)
        self.assertEqual(classify(witnessed).reason, "supervisor_policy_incident_awaiting_owner_projection")
        absent = observe_trace(witnessed, None, "no target write")
        expected = {(p.Action.PROJECT_POLICY, None, None)}
        self.assertEqual(owner_admissions(absent), expected)
        self.assertEqual(owner_admissions(witnessed), expected)
        self.assertTrue(all(step.actor == p.Actor.OWNER_TOOL for step in planned_commands(witnessed)))
        self.assertFalse(serves(witnessed))
        self.assert_refused(replace(witnessed, ledger=None), p.Action.PROJECT_POLICY)
        present = observe_trace(witnessed, phase(prepared).attempt, "target write")
        self.assertEqual(classify(present).reason, "migration_write_without_authorization")
        self.assert_refused(present, p.Action.PROJECT_POLICY)
        projected = act(witnessed, p.Action.PROJECT_POLICY)
        self.assertIsNone(projected.readiness)
        self.assertEqual(projected.policy_projected, (witnessed.policy_log.tail,))

        owner_first = p.sampled_policy_violation(unknown)
        self.assertEqual(p.reconcile(owner_first, evidence(owner_first, omit=p.Check.POLICY)).reason,
                         "host_policy_continuity_unknown")
        current = evidence(owner_first)
        proof, = (item for item in current.attestations if item.check is p.Check.POLICY)
        for candidate in with_conflicting_proof(current, proof):
            conflict = p.reconcile(owner_first, candidate)
            self.assertEqual((conflict.outcome, conflict.reason, conflict.step),
                             (p.Outcome.HOLD, "conflicting_attestations", None))
        decision = classify(owner_first)
        self.assertIsNotNone(decision.step)
        self.assertEqual(decision.step.operation, p.Operation.RECORD_POLICY_WITNESS)
        owner_witness = assert_edge(owner_first, decision.step)
        effects = ((p.Operation.PERSIST_GENERATION_TAINT,) * len(p.PROFILE_SCRATCH)
                   + (p.Operation.CLEAR_POLICY_GUARD, p.Operation.FINISH_POLICY_INVALIDATION))
        for incident in (projected, owner_witness):
            for operation in effects:
                decision = classify(incident)
                self.assertIsNotNone(decision.step)
                self.assertEqual((decision.step.actor, decision.step.operation), (p.Actor.OWNER_TOOL, operation))
                self.assertFalse(serves(incident))
                self.assertTrue(incident.policy_guard or incident.policy_uncertain)
                incident = assert_edge(incident, decision.step)
            self.assertFalse(incident.policy_guard or incident.policy_uncertain)
            self.assertTrue(all(slot.generations[0].tainted for slot in incident.scratches))
            self.assertEqual((incident.container, incident.ledger), (unknown.container, unknown.ledger))
            self.assertFalse(serves(incident))
            self.assertEqual(tuple(planned_commands(incident)), ())

    def test_unknown_allows_enrolled_boot_recovery(self):
        prepared = prepare(enroll(owner_selected()))
        unknown = observe_trace(prepared, None, "unknown target write")
        boot = p.host_restart(unknown, 1)
        self.assertEqual(p.reconcile(boot, evidence(boot, omit=p.Check.OWNER_CLOSE)).reason,
                         "boot_owner_proof_required")
        operations = [p.Operation.RECORD_RESTART_RETIREMENT] * len(p.PROFILE_SCRATCH)
        operations += [p.Operation.RESERVE_GENERATION, p.Operation.RECORD_OPEN_INTENT,
                       p.Operation.OPEN_MAPPING, p.Operation.PUBLISH_GENERATION] * len(p.PROFILE_SCRATCH)
        for operation in (*operations, p.Operation.PUBLISH_READINESS):
            decision = classify(boot)
            self.assertIsNotNone(decision.step)
            self.assertEqual((decision.step.actor, decision.step.operation), (p.Actor.OWNER_TOOL, operation))
            self.assertFalse(serves(boot))
            boot = assert_edge(boot, decision.step)
        self.assertFalse(boot.booting)
        self.assertEqual(boot.readiness, (1, tuple((role, 2) for role in p.PROFILE_SCRATCH)))
        self.assertEqual((boot.container, boot.ledger), (unknown.container, unknown.ledger))
        self.assertEqual(classify(boot).reason, "migration_write_observation_unknown")
        self.assertFalse(serves(boot))
        self.assert_refused(boot, p.Action.START, p.Action.ABANDON, p.Action.WRITE, p.Action.RESCIND)
        withdrawn = replace(unknown, readiness=None)
        decision = classify(withdrawn)
        self.assertIsNotNone(decision.step)
        self.assertEqual((decision.step.actor, decision.step.operation),
                         (p.Actor.OWNER_TOOL, p.Operation.PUBLISH_READINESS))
        self.assertEqual(assert_edge(withdrawn, decision.step), unknown)
        self.assertFalse(serves(unknown))

    def test_unknown_allows_unavailable_scratch_disposition(self):
        prepared = prepare(enroll(owner_selected()))
        boot = settle(p.host_restart(prepared, 1))
        unknown = observe_trace(boot, None, "unknown target write")
        expected = {(p.Action.DISPOSE, role, None) for role in p.PROFILE_SCRATCH}
        self.assertEqual(owner_admissions(boot), expected)
        self.assertEqual(owner_admissions(unknown), expected)
        role = p.PROFILE_SCRATCH[0]
        self.assert_refused(unknown, p.Action.DISPOSE, role=role, omit=p.Check.DISPOSE)
        disposed = act(unknown, p.Action.DISPOSE, role)
        observed = p.host_restart(disposed, 2)
        decision = classify(observed)
        self.assertIsNotNone(decision.step)
        self.assertEqual((decision.step.actor, decision.step.operation),
                         (p.Actor.SUPERVISOR, p.Operation.PROJECT_OWNER_DISPOSITION))
        projected = assert_edge(observed, decision.step)
        row = fact(projected, "owner_disposition", role)
        self.assertEqual((row.attempt, *row.data), disposed.owner_dispositions[0])
        self.assertEqual(replace(projected, ledger=observed.ledger), observed)
        self.assertFalse(serves(projected))

    def test_first_write_unknown_outside_dependency(self):
        fresh = p.initial_owner_selected_state(**initial_observation())
        self.assertEqual(classify(fresh).reason, "no_owner_authorization")
        enrolled = enroll(fresh)
        self.assertTrue(serves(enrolled))
        raw = act(enrolled, p.Action.PREPARE)
        self.assertEqual(classify(raw).step.operation, p.Operation.PROJECT_PREPARED_JOURNAL)
        while fact(raw, "prepared_settled") is None:
            raw = assert_edge(raw, classify(raw).step)
        self.assertEqual(classify(raw).reason, "migration_write_observation_unknown")
        selected = settle(act(settle(observe_trace(raw, None, "no target write")), p.Action.ABANDON))
        unknown = observe_trace(selected, None, "unknown target write")
        self.assertEqual((classify(unknown).outcome, classify(unknown).reason),
                         (p.Outcome.PROCEED, "settled_protocol_state"))
        for role in p.PROFILE_SCRATCH:
            unknown = complete_role(unknown, role)
        released = release(unknown)
        self.assertTrue(serves(released))
        self.assertEqual(phase(act(released, p.Action.PREPARE)).attempt, phase(released).attempt + 1)

    def test_rescind_requires_positive_write_absence(self):
        raw = act(enroll(owner_selected()), p.Action.PREPARE)
        unknown = observe_trace(raw, None, "unknown target write")
        self.assertEqual(classify(unknown).step.operation, p.Operation.PROJECT_PREPARED_JOURNAL)
        with self.assertRaisesRegex(p.Refused, "irreversible_or_unproved_preparation"):
            plan(unknown, p.Action.RESCIND)
        absent = observe_trace(unknown, None, "no target write")
        self.assertEqual(plan(absent, p.Action.RESCIND).operation, p.Operation.RESCIND_PREPARED)
        present = observe_trace(raw, phase(raw).attempt, "target write")
        self.assertEqual(classify(present).reason, "migration_write_without_authorization")
        self.assert_refused(present, p.Action.RESCIND)

    def test_lone_rollback_requires_an_earlier_valid_document(self):
        before = owner_selected()
        after = enroll(before)
        rolled = p.rollback_ledger_document(after, ledger=before.ledger, policy_log=before.policy_log)
        self.assertEqual(rolled.ledger.tail, p.ZERO)
        self.assertEqual(rolled.enrollment, after.enrollment)
        self.assertEqual(classify(rolled).reason, "expected_enrollment_missing")
        different = p._append(before, "unrelated").ledger
        for snapshot in (after.ledger, different, replace(before.ledger, tail=after.ledger.tail)):
            with self.assertRaisesRegex(p.Refused, "earlier_valid_ledger_document_required"):
                p.rollback_ledger_document(after, ledger=snapshot, policy_log=before.policy_log)

    def test_lone_rollback_joint_snapshot_preserves_both_chain_tail_pairs(self):
        # A single atomically replaced document is a storage assumption.
        # The injector validates each prefix, not the co-observation of the pair.
        before = prepare(enroll(owner_selected()))
        after = settle(p.sampled_policy_violation(act(before, p.Action.INVENTORY)))
        chains = ("ledger", "policy_log")
        for chain in chains:
            earlier = getattr(before, chain)
            later = getattr(after, chain)
            self.assertIsInstance(later, p.Ledger)
            self.assertNotEqual(earlier.records, later.records)
            self.assertNotEqual(earlier.tail, later.tail)
            self.assertTrue(p._valid_chain(earlier))
            self.assertTrue(p._valid_chain(later))
            snapshot = {name: getattr(before, name) for name in chains}
            snapshot[chain] = replace(earlier, tail=later.tail)
            with self.assertRaisesRegex(p.Refused, "earlier_valid_ledger_document_required"):
                p.rollback_ledger_document(after, **snapshot)
        rolled = p.rollback_ledger_document(after, ledger=before.ledger, policy_log=before.policy_log)
        self.assertEqual(rolled, replace(after, ledger=before.ledger, policy_log=before.policy_log))
        self.assertEqual(check_rollback(after, before),
                         ("peer-detected", "projected_policy_witness_missing"))

    def test_lone_rollback_hold_owner_admission_after_restart(self):
        before = act(prepare(enroll(owner_selected())), p.Action.INVENTORY)
        reader = act(before, p.Action.READER)
        attempt = phase(reader).attempt
        for site in ("sealed", ".partial", "working"):
            with self.subTest(site=site):
                observed = observe_trace(reader, attempt, site)
                self.assertEqual(check_rollback(observed, before),
                                 ("trace-detected", "capture_residue_without_authorization"))
                held = p.rollback_ledger_document(observed, ledger=before.ledger, policy_log=before.policy_log)
                rebooted = p.host_restart(held, 1)
                self.assertEqual(settle(rebooted), rebooted)
                self.assertEqual(classify(rebooted).reason, "capture_residue_without_authorization")
                assert_rollback_refuses(rebooted)
        observed = observe_trace(reader, attempt, "scratch:decompress")
        self.assertEqual(check_rollback(observed, before),
                         ("trace-detected", "capture_residue_without_authorization"))
        held = p.rollback_ledger_document(observed, ledger=before.ledger, policy_log=before.policy_log)
        restarted = settle(p.host_restart(held, 1))
        self.assertEqual(restarted, settle(p.host_restart(before, 1)))
        self.assertEqual(restarted.ledger, before.ledger)
        self.assertEqual(restarted.container, held.container)
        self.assertFalse(serves(restarted))
        self.assertIsNone(fact(restarted, "reader_authorized"))
        owner_steps = [step for step in planned_commands(restarted) if step.actor == p.Actor.OWNER_TOOL]
        self.assertEqual([(step.operation, step.role) for step in owner_steps],
                         [(p.Operation(p.Action.DISPOSE.value), role) for role in p.PROFILE_SCRATCH])
        bound = dict(fact(restarted, "prepared").data[0])
        for step in owner_steps:
            slot = p._slot(restarted, step.role)
            generation = bound[step.role]
            self.assertGreater(slot.mapping, generation)
            self.assertEqual(slot.generations[generation - 1].retired_by, "restart")
            self.assertFalse(slot.capture_staging)
            self.assert_refused(restarted, p.Action.DISPOSE, role=step.role, omit=p.Check.DISPOSE)
            disposed = assert_edge(restarted, step)
            self.assertEqual(disposed.owner_dispositions[-1][:7],
                             (attempt, step.role, generation, False, "", "mapping-unavailable", ""))
            self.assertEqual(disposed.scratches, restarted.scratches)
            self.assertFalse(serves(disposed))

    def test_lone_rollback_policy_receipts(self):
        start = prepare(enroll(owner_selected()))
        for supervisor_first in (True, False):
            with self.subTest(supervisor_first=supervisor_first):
                state = start
                for incident in ("prior", "repeat"):
                    before = (supervisor_sample(state, incident) if supervisor_first
                              else p.sampled_policy_violation(state))
                    witnessed = assert_edge(before, classify(before).step)
                    self.assertEqual(check_rollback(witnessed, before)[0], "crash-equivalent")
                    projected = act(witnessed, p.Action.PROJECT_POLICY) if supervisor_first else witnessed
                    state = settle(projected)
                self.assertTrue(all(p._slot(state, role).generations[0].tainted for role in p.PROFILE_SCRATCH))
                self.assertEqual(check_rollback(state, before),
                                 ("peer-detected", "projected_policy_witness_missing"))
                rolled = p.rollback_ledger_document(state, ledger=before.ledger, policy_log=before.policy_log)
                self.assert_refused(rolled, p.Action.PROJECT_POLICY, p.Action.INVENTORY)
                last = state.policy_log.records[-1]
                altered = (*last.data[:2], "c" * 64, *last.data[3:])
                substituted = p._append(rolled, last.kind, last.attempt, *altered, policy=True)
                self.assertTrue(p._valid_chain(substituted.policy_log))
                self.assertEqual(classify(substituted).reason, "projected_policy_witness_missing")

    def test_lone_rollback_owner_scratch_records(self):
        role = p.PROFILE_SCRATCH[0]
        selected = select(enroll(owner_selected()))
        removed = act(selected, p.Action.REMOVE_PATHS, role)
        completed = complete_role(selected, role)
        self.assertIsNone(p._slot(completed, role).request)
        self.assertEqual(check_rollback(completed, removed),
                         ("peer-detected", "completed_request_authorization_missing"))
        requested = settle(act(removed, p.Action.REQUEST, role))
        restarted = settle(p.host_restart(requested, 1))
        disposed = act(restarted, p.Action.DISPOSE, role)
        self.assertEqual(check_rollback(disposed, removed),
                         ("peer-detected", "owner_disposition_authorization_missing"))
        self.assertEqual(check_rollback(settle(disposed), disposed)[0], "crash-equivalent")
        for fence in ("authority", "journal", "stage_marker"):
            lost = replace(disposed, container=replace(disposed.container, **{fence: None}))
            self.assertEqual(classify(lost).reason, "owner_disposition_fence_missing_or_stale")
        unprojected = act(prepare(enroll(owner_selected())), p.Action.ABANDON)
        while classify(unprojected).step.operation != p.Operation.SETTLE_SELECTED:
            unprojected = assert_edge(unprojected, classify(unprojected).step)
        settled = settle(unprojected)
        unavailable = settle(p.host_restart(settled, 1))
        disposed = act(unavailable, p.Action.DISPOSE, role)
        self.assertEqual(check_rollback(disposed, unprojected),
                         ("peer-detected", "owner_disposition_authorization_missing"))

    def test_z_exploration(self):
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
            out.write("# Gate B protocol model reachable states, round 11\n\n"
                      "Three scratch roles under SSDP 7.2.1. Numbered rows form the principal "
                      "schedule. Each state derives from its predecessor and edge. Incident groups "
                      "list independent perturbations of the numbered observation. Group identifiers "
                      "are local to the owner-selected profile. The full default-hold comparators "
                      "run separately and are summarized in the round 11 evidence. "
                      "The rollback column counts each earlier document along the state path. "
                      "State 12 / `inode_reuse:live` preserves the round 7 I60 discriminator. "
                      "See the evidence for exact bounds and additional executable schedules.\n\n")
        self.assertEqual({action.value for action in p.Action if action in p._OWNER_OPERATIONS}, OWNER_ACTIONS)
        settings = (("owner_selected", owner_selected()),
                    *((f"{rule.value}/hold", initial(rule)) for rule in p.RestoreRule))
        for label, state in settings:
            with self.subTest(setting=label):
                start = perf_counter()
                profile_out = out if label == "owner_selected" else None
                if profile_out:
                    profile_out.write("## Owner-selected profile, restore_via_tool with OD-7 enabled\n\n"
                                      "| State | Parent | Edge | Decision | Reason | May serve | Incidents | Lone rollbacks |\n"
                                      "|---|---|---|---|---|---|---|---|\n")
                exploration = Exploration(state.restore_rule, profile_out).run(state)
                self.report_exploration(exploration, label, start)
                for operation in ("settle_prepared", "settle_migration_started", "settle_selected",
                                  "settle_sealed", "settle_released", "mark_enrollment_terminal",
                                  "record_request_completion", "publish_readiness", "finish_rescission"):
                    self.assertGreater(exploration.ops[operation], 0, operation)
                enrollment_end = ("host_restart_every_principal_state", "enrollment_terminal")
                direct = Counter({enrollment_end: 480})
                targets = Counter({enrollment_end: 720,
                                   ("host_restart_every_principal_state", "started_recovery_path_unproved"): 16})
                if not state.resume_interrupted_nonce_registration:
                    persistent_loss = Counter({
                        ("host_restart_every_principal_state", "interrupted_registration_descriptor_lost"): 46,
                        ("process_crash_registration_prefix", "interrupted_registration_descriptor_lost"): 28,
                        ("process_crash_local_sync_lost", "interrupted_registration_descriptor_lost"): 18,
                    })
                    direct.update(persistent_loss)
                    targets.update(persistent_loss)
                self.assertEqual(exploration.clean_terminal_endpoints, direct)
                self.assertEqual(exploration.clean_terminal_targets, targets)

    def report_exploration(self, exploration, label, start):
        exploration.summarize()
        owner_counts = {action.name: exploration.owner_admitted[action]
                        for action in p.Action if action.value in OWNER_ACTIONS}
        print(f"{label} owner admissions with either observation {owner_counts}", flush=True)
        print(f"{label} 11d unknown decision changes {dict(exploration.round_11d_decision_changes)}", flush=True)
        print(f"{label} exit targets {dict(exploration.exit_targets)}", flush=True)
        print(f"{label} clean terminal direct {dict(exploration.clean_terminal_endpoints)} "
              f"targets {dict(exploration.clean_terminal_targets)}", flush=True)
        print(f"{label} hold exceptions {dict(exploration.exceptions)}", flush=True)
        print(f"{label} lone ledger rollbacks {dict(exploration.rollbacks)}", flush=True)
        print(f"{label} injected states {dict(exploration.injected_states)} "
              f"policy eligible {exploration.policy_eligible}", flush=True)
        print(f"{label} injected rollbacks {dict(exploration.injected_rollbacks)}", flush=True)
        print(f"{label} decision cuts {dict(exploration.decision_cuts)}", flush=True)
        print(f"{label} {dict(exploration.counts)} elapsed={perf_counter() - start:.3f}s", flush=True)
        if exploration.failures:
            print(f"{label} unexplained exit failures: {list(exploration.failures)}", flush=True)
            (origin, reason), state = next(iter(exploration.failures.items()))
            check(False, "no bounded exit or listed hold", state, f"{origin}/{reason}")

    def test_no_write_boundary_round4_state_307(self):
        rescinded = settle(act(act(enroll(initial()), p.Action.PREPARE), p.Action.RESCIND))
        state = prepare(rescinded)
        for action in (p.Action.INVENTORY, p.Action.READER, p.Action.IMAGE):
            state = settle(act(state, action))
        self.assertEqual(phase(append_decision(state, p.Action.ABANDON)).kind, p.Phase.SELECTED)
        started = act(state, p.Action.START)
        while True:
            self.assert_refused(started, p.Action.ABANDON)
            if not classify(started).step:
                break
            started = assert_edge(started, classify(started).step)
        self.assertIsNotNone(fact(started, "migration_started_settled"))
        self.assertIsNone(fact(started, "migration_write"))
        self.assertFalse(serves(started))
        written = act(started, p.Action.WRITE)
        self.assertEqual(phase(append_decision(written, p.Action.FORWARD)).kind, p.Phase.SELECTED)
        restarted = settle(p.host_restart(started, 1))
        self.assertEqual(classify(restarted).reason, "started_before_first_write_restart_requires_disposition")
        self.assertFalse(serves(restarted))
        for role in p.PROFILE_SCRATCH:
            restarted = settle(act(restarted, p.Action.DISPOSE, role))
        self.assertEqual(classify(restarted).reason, "started_recovery_path_unproved")
        self.assert_refused(restarted, p.Action.WRITE, p.Action.ABANDON, p.Action.FORWARD, p.Action.CORRECTED)
        self.assertFalse(serves(restarted))

    def test_od6_accepted_residual_registered_identity_across_restart(self):
        state = enroll(owner_selected())
        state = changed_directory(state, "live", inode_generation=17)
        prepared = prepare(state)
        restarted = settle(p.host_restart(prepared, 1))
        live = p._directory(restarted, "live")
        no_descriptor = changed_directory(restarted, "live", object_id="")
        self.assertEqual(classify(no_descriptor).reason, "bound_scratch_requires_explicit_disposition")
        for role in p.PROFILE_SCRATCH:
            no_descriptor = settle(act(no_descriptor, p.Action.DISPOSE, role))
        self.assertEqual(classify(no_descriptor).outcome, p.Outcome.PROCEED)
        self.assertIsNotNone(plan(no_descriptor, p.Action.ABANDON))
        for generation in (-1, 18):
            replacement = changed_directory(
                restarted, "live", object_id="restored directory", inode_generation=generation)
            self.assertEqual(classify(replacement).reason, "directory_continuity_unproved")
            self.assert_refused(replacement, p.Action.ABANDON)
        # OD-6 accepts replacement of the registered object with the full tuple and nonce intact.
        residual_alias = changed_directory(no_descriptor, "live", object_id="restored directory")
        self.assertEqual(classify(residual_alias).outcome, p.Outcome.PROCEED)
        self.assertIsNotNone(plan(residual_alias, p.Action.ABANDON))
        planned_without_generation = changed_directory(state, "live", inode_generation=-1)
        self.assert_refused(planned_without_generation, p.Action.PREPARE)
        changed_protection = restarted
        for role in p.PERSISTENT_ROLES:
            changed_protection = changed_directory(changed_protection, role, protection_identity="luks:other:1")
        self.assertEqual(classify(changed_protection).reason, "directory_continuity_unproved")
        for nonce in ("", live.final + "00"):
            replaced = changed_directory(restarted, "live", object_id="new descriptor", final=nonce)
            self.assertEqual(classify(replaced).reason, "registered_nonce_missing_or_unverified")
            self.assert_refused(replaced, p.Action.ABANDON)
        interrupted = act(enroll(initial()), p.Action.PREPARE)
        while classify(interrupted).step.operation != p.Operation.WRITE_NONCE_TEMPORARY:
            interrupted = assert_edge(interrupted, classify(interrupted).step)
        interrupted = settle(p.host_restart(interrupted, 1))
        self.assertEqual(classify(interrupted).reason, "interrupted_registration_descriptor_lost")

    def test_supervisor_records_before_owner_projection(self):
        state = enroll(initial())
        sampled = supervisor_sample(state, "supervisor-first")
        self.assertEqual(sampled.policy_log, state.policy_log)
        self.assert_refused(sampled, p.Action.ADMIT, p.Action.PREPARE, p.Action.PROJECT_POLICY)
        before_record = p.process_crash(sampled)
        self.assertEqual(before_record.policy_log, state.policy_log)
        self.assertIsNone(before_record.policy_sample)
        no_resample = replace(evidence(before_record), policy_sample_clean=False)
        self.assertFalse(p.may_serve(before_record, no_resample))
        self.assertEqual(p.reconcile(before_record, no_resample).reason, "current_clean_policy_sample_required")
        self.assertTrue(serves(before_record))
        resampled = supervisor_sample(before_record, "next-sample")
        self.assertEqual(classify(resampled).step.after.policy_log.records[-1].data[0], "next-sample")
        first = classify(sampled).step
        self.assertEqual(first.operation, p.Operation.RECORD_POLICY_WITNESS)
        recorded = assert_edge(sampled, first)
        self.assertEqual(recorded.readiness, state.readiness)
        self.assertEqual(recorded.scratches, state.scratches)
        self.assertEqual(recorded.policy_log.records[-1].data[0], "supervisor-first")
        for held in (recorded, p.process_crash(recorded), p.host_restart(recorded, 1)):
            self.assertEqual(classify(held).reason, "supervisor_policy_incident_awaiting_owner_projection")
            self.assertFalse(serves(held))
            self.assert_refused(held, p.Action.PREPARE)
            projected = act(held, p.Action.PROJECT_POLICY)
            self.assertIsNone(projected.readiness)
            for ref in projected.policy_uncertain:
                self.assertIn(ref, recorded.policy_log.records[-1].data[1])
            complete = settle(projected)
            self.assertTrue(all(slot.generations[0].tainted for slot in complete.scratches))
            self.assertFalse(serves(complete))

    def test_lifecycle_exclusion_at_readiness_and_use(self):
        idle = enroll(initial())
        for mode in (None, p.LockMode.EXCLUSIVE):
            incorrect = replace(evidence(idle), lifecycle_lock=mode)
            self.assertFalse(p.may_serve(idle, incorrect))
            with self.assertRaisesRegex(p.Refused, "lifecycle_lock_required"):
                p.begin(idle, p.Action.ADMIT, incorrect, actor=p.Actor.SUPERVISOR)
        started = prepare(idle)
        for action in (p.Action.INVENTORY, p.Action.READER, p.Action.IMAGE, p.Action.START):
            started = settle(act(started, action))
        for state, action, role in (
            (idle, p.Action.ADMIT, None),
            (started, p.Action.WRITE, None),
            (select(idle), p.Action.REMOVE_PATHS, p.PROFILE_SCRATCH[0]),
        ):
            step = plan(state, action, role)
            stale_lock = replace(evidence(state), lifecycle_lock=None)
            with self.assertRaisesRegex(p.Refused, "lifecycle_lock_required"):
                p.apply(state, step, actor=p.Actor.SUPERVISOR, evidence=stale_lock)
            reacquired = replace(evidence(state), lifecycle_session="new-acquisition")
            with self.assertRaisesRegex(p.Refused, "supervisor_lifecycle_session_changed"):
                p.apply(state, step, actor=p.Actor.SUPERVISOR, evidence=reacquired)
            assert_edge(state, step)
        with self.assertRaisesRegex(p.Refused, "lifecycle_lock_required"):
            p.begin(initial(), p.Action.AUTHORIZE, evidence(initial()), actor=p.Actor.OWNER_TOOL)

    def test_five_nine_edge_taint_exits(self):
        # Independent reconstructions of L-2. There are nine unresolved,
        # retired generations, and every advancing command resolves only one.
        for variant in range(5):
            with self.subTest(variant=variant):
                state = enroll(initial())
                for boot in range(1, 4):
                    if variant & (1 << (boot - 1)):
                        witnessed = settle(supervisor_sample(state, f"supervisor-{boot}"))
                        state = settle(act(witnessed, p.Action.PROJECT_POLICY))
                    else:
                        state = settle(p.sampled_policy_violation(state))
                    state = settle(p.host_restart(state, boot))
                pending = {(slot.role, item.number) for slot in state.scratches
                           for item in slot.generations if item.tainted}
                self.assertEqual(len(pending), 9)
                self.assertEqual(classify(state).reason, "other_tainted_generation_requires_owner_resolution")
                self.assertEqual(exit_distance(state, classify(state), restart=False), 9)
                unresolved = pending
                for role, number in sorted(pending):
                    self.assertFalse(serves(state))
                    self.assertTrue(all(step.operation == p.Operation.OWNER_RESOLVES_UNBOUND_SCRATCH
                                        for step in planned_commands(state)))
                    state = settle(act(state, p.Action.RESOLVE_UNBOUND, role, generation=number))
                    after = pending - {(name, item) for _, name, item, *_ in state.owner_dispositions}
                    self.assertEqual(after, unresolved - {(role, number)})
                    unresolved = after
                self.assertTrue(serves(state))
        print("L-2 five reconstructed taint cases: 9 explicit edges each", flush=True)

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

    def test_prebarrier_crash_and_restart_allow_projection_or_exact_rescission(self):
        prepared = act(enroll(initial()), p.Action.PREPARE)
        profile_prepared = act(enroll(owner_selected()), p.Action.PREPARE)
        for prefix in range(4):
            for interrupt in (p.process_crash, lambda state: p.host_restart(state, 1)):
                state = interrupt(prepared)
                while state.booting:
                    state = assert_edge(state, classify(state).step)
                decision = classify(state)
                self.assertIsNone(decision.step)
                self.assertEqual(decision.reason, "interrupted_registration_requires_rescission"
                                 if prefix < 2 else "interrupted_registration_descriptor_lost")
                self.assert_refused(state, p.Action.INVENTORY, p.Action.READER, p.Action.START, p.Action.ABANDON)
                self.assertFalse(serves(state))
                if prefix < 2:
                    self.assert_refused(state, p.Action.RESCIND, omit=p.Check.ABANDON)
                    self.assert_refused(changed_directory(state, "custody", inode_generation=-1), p.Action.RESCIND)
                    self.assert_refused(changed_directory(state, "stage", temporary="extra"), p.Action.RESCIND)
                    rescinded = act(state, p.Action.RESCIND)
                    for again in (p.process_crash(rescinded), p.host_restart(rescinded, 2)):
                        cleaned = settle(again)
                        self.assertIsNone(phase(cleaned))
                        self.assertTrue(serves(cleaned))
                else:
                    self.assert_refused(state, p.Action.RESCIND)
                interrupted = interrupt(profile_prepared)
                while interrupted.booting:
                    interrupted = assert_edge(interrupted, classify(interrupted).step)
                self.assertEqual(classify(interrupted).step.operation, classify(profile_prepared).step.operation)
                projected = settle(interrupted)
                if state.boot:
                    for role in p.PROFILE_SCRATCH:
                        projected = settle(act(projected, p.Action.DISPOSE, role))
                self.assertEqual(classify(projected).outcome, p.Outcome.PROCEED)
                self.assertFalse(serves(projected))
            prepared = assert_edge(prepared, classify(prepared).step)
            profile_prepared = assert_edge(profile_prepared, classify(profile_prepared).step)
        self.assertIsNotNone(fact(prepared, "prepared_settled"))

    def test_registration_intent_separates_untouched_and_exposed_roles(self):
        self.assertFalse(initial().resume_interrupted_nonce_registration)
        for start in (initial(), owner_selected()):
            self.check_registration_intents(start)

    def check_registration_intents(self, start):
        state = act(enroll(start), p.Action.PREPARE)
        resume = start.resume_interrupted_nonce_registration
        while classify(state).step:
            step = classify(state).step
            if step.operation == p.Operation.BEGIN_NONCE_REGISTRATION:
                role = step.role
                untouched = changed_directory(p.process_crash(state), role, object_id="new held descriptor")
                if role in p.PERSISTENT_ROLES and not resume:
                    self.assertEqual(classify(untouched).reason, descriptor_loss_reason(role))
                else:
                    self.assertEqual(classify(untouched).step.operation, step.operation)
                    self.assertEqual(p.reconcile(untouched, evidence(untouched, omit=p.Check.PREPARE)).reason,
                                     "registration_preflight_revalidation_required")
                unexpected = changed_directory(untouched, role, temporary="unexpected")
                self.assertEqual(classify(unexpected).reason, "nonce_present_without_registration_intent")
                exposed = assert_edge(state, step)
                for current in (state, exposed):
                    changed = changed_directory(current, role, object_id="changed in held session")
                    self.assertEqual(classify(changed).reason, "registration_descriptor_required")
                crashed = p.process_crash(exposed)
                if resume and role in p.PERSISTENT_ROLES:
                    self.assertEqual(classify(crashed).step.operation, p.Operation.RESUME_NONCE_REGISTRATION)
                else:
                    self.assertEqual(classify(crashed).reason, descriptor_loss_reason(role))
                self.assert_refused(crashed, p.Action.RESCIND, p.Action.ABANDON)
            state = assert_edge(state, step)

    def test_od7_accepted_residual_round7_state_12_i60_empty_nonce(self):
        for start in (initial(), owner_selected()):
            resume = start.resume_interrupted_nonce_registration
            prefix = act(enroll(start), p.Action.PREPARE)
            while not fact(prefix, "prepared_settled"):
                prefix = assert_edge(prefix, classify(prefix).step)
            step = classify(prefix).step
            self.assertEqual((step.operation, step.role), (p.Operation.BEGIN_NONCE_REGISTRATION, "live"))
            binding = fact(prefix, "prepared").data[1][0]
            self.assertEqual(binding.role, "live")
            self.assertIsNone(fact(prefix, "nonce_registration_intent", "live"))
            with self.subTest(resume=resume):
                # OD-7 accepts this distinct object with an equal captured tuple and empty nonce paths.
                alias = p.process_crash(changed_directory(
                    prefix, "live", object_id=binding.object_id + "/replacement", temporary="", final=""))
                self.assertEqual(replace(p._directory(alias, "live"), object_id=binding.object_id),
                                 p._directory(prefix, "live"))
                self.assertFalse(serves(alias))
                self.assert_refused(alias, p.Action.RESCIND, p.Action.ABANDON, p.Action.START, p.Action.WRITE)
                if not resume:
                    held = classify(alias)
                    self.assertEqual(held.reason, "interrupted_registration_descriptor_lost")
                    self.assertIsNone(held.step)
                    self.assertEqual(exit_witness(alias, held, cause="nonce"), (0, held.reason))
                    continue
                intent = classify(alias).step
                self.assertEqual(intent.operation, p.Operation.BEGIN_NONCE_REGISTRATION)
                self.assertEqual(p.reconcile(alias, evidence(alias, omit=p.Check.PREPARE)).reason,
                                 "registration_preflight_revalidation_required")
                with self.assertRaisesRegex(p.Refused, "registration_preflight_revalidation_required"):
                    p.apply(alias, intent, actor=p.Actor.SUPERVISOR, evidence=evidence(alias, omit=p.Check.PREPARE))
                for generation in (-1, binding.inode_generation + 1):
                    self.assertEqual(classify(changed_directory(alias, "live", inode_generation=generation)).reason,
                                     "directory_continuity_unproved")
                registered = assert_edge(alias, intent)
                for effect in (p.Operation.WRITE_NONCE_TEMPORARY, p.Operation.SYNC_NONCE_TEMPORARY,
                               p.Operation.RENAME_NONCE, p.Operation.SYNC_VISIBLE_NONCE,
                               p.Operation.SYNC_NONCE_DIRECTORY, p.Operation.MARK_REGISTERED):
                    step = classify(registered).step
                    self.assertEqual((step.operation, step.role), (effect, "live"))
                    registered = assert_edge(registered, step)
                self.assertEqual(fact(registered, "registered").data[0], binding)
                self.assertEqual(p._directory(registered, "live").final, binding.nonce)
                self.assertEqual(phase(append_decision(settle(registered), p.Action.ABANDON)).kind, p.Phase.SELECTED)

    def test_post_intent_continuation(self):
        counts = Counter()
        for start in (initial(), owner_selected()):
            resume = start.resume_interrupted_nonce_registration
            prefix = act(enroll(start), p.Action.PREPARE)
            while (step := classify(prefix).step) is not None:
                if step.operation.value in POST_INTENT_OPERATIONS:
                    role = step.role
                    if not resume:
                        crashed = p.process_crash(prefix)
                        held = classify(crashed)
                        self.assertEqual(held.reason, descriptor_loss_reason(role))
                        if role not in p.PERSISTENT_ROLES:
                            self.assertNotIn(held.reason, TERMINAL_HOLDS | EVIDENCE_LOSS_HOLDS)
                            self.assert_refused(crashed, p.Action.DISPOSE, role=role)
                            self.assertEqual(exit_witness(crashed, held, cause="descriptor"),
                                             (4, "settled_protocol_state"))
                        else:
                            self.assertEqual(exit_witness(crashed, held, cause="descriptor"), (0, held.reason))

                    for interrupt in (p.process_crash, lambda state: p.host_restart(state, 1)):
                        observed = interrupt(prefix)
                        recovered = settle(observed)
                        if recovered.boot and (resume or role not in p.PERSISTENT_ROLES):
                            self.assertEqual(classify(recovered).reason,
                                             "bound_scratch_requires_explicit_disposition")
                            for scratch in p.PROFILE_SCRATCH:
                                recovered = settle(act(recovered, p.Action.DISPOSE, scratch))
                        if (resume and role in p.PERSISTENT_ROLES
                                or recovered.boot and role not in p.PERSISTENT_ROLES):
                            self.assertEqual(classify(recovered).outcome, p.Outcome.PROCEED)
                        else:
                            self.assertEqual(classify(recovered).reason, descriptor_loss_reason(role))
                        self.assertFalse(serves(recovered))
                        counts[resume, bool(observed.boot)] += 1
                prefix = assert_edge(prefix, step)
        self.assertEqual(counts, {(resume, restart): 36 for resume in (False, True) for restart in (False, True)})
        print(f"focused post-intent placements (resume, host restart) {dict(counts)}", flush=True)

    def test_resumed_nonce_preflight_and_syncs(self):
        prefix = act(enroll(owner_selected()), p.Action.PREPARE)
        while classify(prefix).step.operation != p.Operation.MARK_REGISTERED:
            prefix = assert_edge(prefix, classify(prefix).step)
        role = "live"
        observed = p._directory(prefix, role)
        # Inject surviving receipts from the lost session to exercise the reset.
        reacquired = replace(p.process_crash(prefix), nonce_sync=prefix.nonce_sync)
        continuation = classify(reacquired).step
        self.assertIsNotNone(continuation)
        self.assertEqual(continuation.operation, p.Operation.RESUME_NONCE_REGISTRATION)
        self.assertEqual(p.reconcile(reacquired, evidence(reacquired, omit=p.Check.PREPARE)).reason,
                         "registration_preflight_revalidation_required")
        with self.assertRaisesRegex(p.Refused, "registration_preflight_revalidation_required"):
            p.apply(reacquired, continuation, actor=p.Actor.SUPERVISOR,
                    evidence=evidence(reacquired, omit=p.Check.PREPARE))
        self.assertFalse(serves(reacquired))
        self.assert_refused(reacquired, p.Action.RESCIND, p.Action.ABANDON, p.Action.READER, p.Action.START)
        for changes in (
            {"filesystem": "other fs"}, {"protection": "other protection"},
            {"protection_identity": "other identity"}, {"inode": observed.inode + 1},
            {"inode_generation": -1}, {"inode_generation": observed.inode_generation + 1},
            {"system_identifier": "different cluster"},
        ):
            altered = changed_directory(reacquired, role, **changes)
            self.assertIn(classify(altered).reason, {"directory_continuity_unproved", "persistent_allocation_not_ready"})
        for changes, reason in (
            ({"object_id": ""}, "registration_descriptor_required"),
            ({"final": "other"}, "unexpected_nonce_file"),
            ({"temporary": "extra"}, "unexpected_nonce_file"),
            ({"final": "", "temporary": "other"}, "unexpected_nonce_temporary"),
        ):
            self.assertEqual(classify(changed_directory(reacquired, role, **changes)).reason, reason)

        resumed = assert_edge(reacquired, continuation)
        with self.assertRaisesRegex(p.Refused, "stale_step"):
            p.apply(resumed, classify(prefix).step, actor=p.Actor.SUPERVISOR, evidence=evidence(resumed))
        for effect in (p.Operation.SYNC_VISIBLE_NONCE, p.Operation.SYNC_NONCE_DIRECTORY, p.Operation.MARK_REGISTERED):
            self.assertEqual(classify(resumed).step.operation, effect)
            resumed = assert_edge(resumed, classify(resumed).step)
        self.assertEqual(fact(resumed, "registered").data[0], prefix.nonce_sync.binding)
        self.assertEqual(classify(changed_directory(resumed, role, final="")).reason,
                         "registered_nonce_missing_or_unverified")
        self.assertEqual(classify(p.process_crash(assert_edge(reacquired, continuation))).step.operation,
                         p.Operation.RESUME_NONCE_REGISTRATION)
        # OD-7 accepted residual after intent, with the same captured tuple and no nonce.
        alias = changed_directory(p.process_crash(prefix), role, object_id="different allocation", final="")
        held = replace(alias, resume_interrupted_nonce_registration=False)
        self.assertEqual(classify(held).reason, descriptor_loss_reason(role))
        self.assertEqual(classify(alias).step.operation, p.Operation.RESUME_NONCE_REGISTRATION)
        completed = settle(alias)
        self.assertIn(prefix.nonce_sync.binding, (row.data[0] for row in facts(completed) if row.kind == "registered"))
        self.assertEqual(p._directory(completed, role).final, prefix.nonce_sync.binding.nonce)

    def test_project_owner_disposition_before_readiness(self):
        role = p.PROFILE_SCRATCH[0]
        prepared = prepare(enroll(initial()))
        state = settle(p.host_restart(prepared, 1))
        self.assert_refused(state, p.Action.DISPOSE, role=role, omit=p.Check.DISPOSE)
        disposed = act(state, p.Action.DISPOSE, role)
        observed = p.host_restart(disposed, 2)
        self.assertIsNone(observed.readiness)
        self.assertIsNone(fact(observed, "owner_disposition", role))
        self.assertEqual(observed.owner_dispositions, disposed.owner_dispositions)
        self.assertFalse(serves(observed))
        self.assertEqual(p.reconcile(observed).reason, "lifecycle_lock_required")
        current = evidence(observed, omit=p.Check.OWNER_CLOSE)
        unclean = replace(current, policy_sample_clean=False)
        self.assertEqual(p.reconcile(observed, unclean).reason, "current_clean_policy_sample_required")
        no_ledger = replace(observed, ledger=None)
        self.assertEqual(classify(no_ledger).reason, "ledger_missing_or_chain_broken")
        for line, reason in ((None, "owner_enrollment_line_missing"),
                             (replace(observed.enrollment, identity="other line"), "enrollment_binding_mismatch")):
            held = classify(replace(observed, enrollment=line))
            self.assertEqual(held.reason, reason)
            self.assertIsNone(held.step)
        sampled = supervisor_sample(observed, "pending")
        witnessed = assert_edge(sampled, classify(sampled).step)
        self.assertEqual(classify(witnessed).reason, "supervisor_policy_incident_awaiting_owner_projection")

        projection = p.reconcile(observed, current).step
        self.assertIsNotNone(projection)
        self.assertEqual(projection.operation, p.Operation.PROJECT_OWNER_DISPOSITION)
        self.assertEqual(projection.actor, p.Actor.SUPERVISOR)
        for invalid, reason in (
            (evidence(observed, lock=p.LockMode.EXCLUSIVE), "lifecycle_lock_required"),
            (replace(current, lifecycle_session="other acquisition"), "supervisor_lifecycle_session_changed"),
            (unclean, "current_clean_policy_sample_required"),
        ):
            with self.assertRaisesRegex(p.Refused, reason):
                p.apply(observed, projection, actor=p.Actor.SUPERVISOR, evidence=invalid)
        projected = p.apply(observed, projection, actor=p.Actor.SUPERVISOR, evidence=current)
        row = fact(projected, "owner_disposition", role)
        self.assertEqual((row.attempt, *row.data), observed.owner_dispositions[0])
        self.assertEqual(replace(projected, ledger=observed.ledger), observed)
        self.assertEqual(p.reconcile(projected, evidence(projected, omit=p.Check.OWNER_CLOSE)).reason,
                         "boot_owner_proof_required")
        self.assertFalse(serves(projected))
        settled = settle(projected)
        self.assertEqual(sum(row.kind == "owner_disposition" for row in facts(settled)), 1)
        self.assertIsNotNone(settled.readiness)
        same_boot = replace(disposed, readiness=None)
        self.assertEqual(classify(same_boot).step.operation, p.Operation.PROJECT_OWNER_DISPOSITION)

    def test_rescission_with_taint_and_lost_descriptor(self):
        planned = act(enroll(initial()), p.Action.PREPARE)
        prefix = assert_edge(planned, classify(planned).step)
        rescinded = act(prefix, p.Action.RESCIND)
        held = settle(p.sampled_policy_violation(rescinded))
        self.assertEqual(classify(held).reason, "other_tainted_generation_requires_owner_resolution")
        self.assertEqual(exit_distance(held, classify(held)), 4)
        booted = settle(p.host_restart(held, 1))
        for role in p.PROFILE_SCRATCH:
            booted = settle(act(booted, p.Action.RESOLVE_UNBOUND, role, generation=1))
        self.assertIsNone(phase(booted))
        self.assertTrue(serves(booted))

    def test_attestation_origin_and_scope(self):
        role, other, _ = p.PROFILE_SCRATCH
        selected = select(enroll(initial()))
        env = evidence(selected, omit=p.Check.REMOVE)
        for proof in (p.Attestation(p.Check.REMOVE, p.Actor.OWNER_TOOL, "bad", role, 1),
                      p.Attestation(p.Check.REMOVE, p.Actor.SUPERVISOR, "bad", other, 1),
                      p.Attestation(p.Check.REMOVE, p.Actor.SUPERVISOR, "bad", role, 2)):
            with self.assertRaises(p.Refused):
                p.begin(selected, p.Action.REMOVE_PATHS, replace(env, attestations=(*env.attestations, proof)),
                        actor=p.Actor.SUPERVISOR, role=role)
        measured = act(selected, p.Action.REMOVE_PATHS, role)
        tainted = settle(p.sampled_policy_violation(measured))
        self.assert_refused(tainted, p.Action.DISPOSE, p.Action.REMOVE_PATHS, role=role)
        rebooted = settle(p.host_restart(tainted, 1))
        env = evidence(rebooted, omit=p.Check.DISPOSE, lock=p.LockMode.EXCLUSIVE)
        stale = p.Attestation(p.Check.DISPOSE, p.Actor.OWNER_TOOL, "bad", role, 1, "another-incident")
        with self.assertRaises(p.Refused):
            p.begin(rebooted, p.Action.DISPOSE, replace(env, attestations=(*env.attestations, stale)),
                    actor=p.Actor.OWNER_TOOL, role=role)
        resolved = settle(act(rebooted, p.Action.DISPOSE, role))
        removal = fact(resolved, "scratch_paths_removed", role)
        self.assertEqual(fact(resolved, "owner_disposition", role).data[4], removal.digest)
        self.assertEqual(classify(replace(resolved, owner_dispositions=())).reason,
                         "owner_disposition_record_missing")

    def test_policy_incident_around_observed_slot_move(self):
        written = forward_ready(enroll(initial()))
        premature = settle(p.host_restart(settle(p.sampled_policy_violation(swap(written))), 1))
        self.assert_refused(premature, p.Action.DISPOSE, role=p.PROFILE_SCRATCH[0])
        retained = settle(act(written, p.Action.RETAIN_ORIGINAL))
        for before_move in (False, True):
            observed = retained if before_move else swap(retained)
            tainted = settle(p.sampled_policy_violation(observed))
            if before_move:
                tainted = swap(tainted)
            self.assertEqual(classify(tainted).reason, "restart_required_for_disposition")
            self.assert_refused(tainted, p.Action.EXCHANGE)
            rebooted = settle(p.host_restart(tainted, 1))
            role = p.PROFILE_SCRATCH[0]
            self.assert_refused(rebooted, p.Action.DISPOSE, role=role, omit=p.Check.DISPOSE)
            self.assert_refused(changed_directory(rebooted, "live", object_id="replacement", inode=999),
                                p.Action.DISPOSE, role=role)
            self.assert_refused(rebooted, p.Action.EXCHANGE)
            for role in p.PROFILE_SCRATCH:
                self.assertIn((p.Action.DISPOSE.value, role),
                              [(step.operation.value, step.role) for step in planned_commands(rebooted)])
                rebooted = settle(act(rebooted, p.Action.DISPOSE, role))
                self.assertTrue(fact(rebooted, "owner_disposition", role))
            moved = settle(act(rebooted, p.Action.EXCHANGE))
            self.assertEqual(classify(moved).outcome, p.Outcome.PROCEED)
            self.assertEqual(phase(append_decision(moved, p.Action.CORRECTED)).kind, p.Phase.SELECTED)

    def test_exit_requires_outcome_beyond_admitted_command(self):
        retained = settle(act(forward_ready(enroll(initial())), p.Action.RETAIN_ORIGINAL))
        rebooted = settle(p.host_restart(settle(p.sampled_policy_violation(swap(retained))), 1))
        decision = classify(rebooted)
        self.assertEqual(decision.outcome, p.Outcome.HOLD)
        self.assertTrue(tuple(planned_commands(rebooted)))
        self.assertIsNone(exit_distance(rebooted, decision, bound=1, restart=False))
        self.assertEqual(exit_distance(rebooted, decision, bound=4, restart=False), 4)

    def test_exit_exception_requires_injected_loss(self):
        retained = settle(act(forward_ready(enroll(initial())), p.Action.RETAIN_ORIGINAL))
        replaced = changed_directory(retained, "live", object_id="replacement", inode=999)
        decision = classify(replaced)
        self.assertEqual(decision.reason, "directory_continuity_unproved")
        exploration = Exploration(retained.restore_rule, None)
        exploration.verify_exit(replaced, decision, "directory_removed:live")
        self.assertEqual(exploration.exceptions[decision.reason, "evidence loss"], 1)
        self.assertFalse(exploration.failures)
        exploration.verify_exit(replaced, decision, "loss:ledger_file")
        self.assertIn(("loss:ledger_file", decision.reason), exploration.failures)
        exploration.verify_exit(replaced, decision, "sampled_policy_violation")
        self.assertIn(("sampled_policy_violation", decision.reason), exploration.failures)

        prepared = act(enroll(initial()), p.Action.PREPARE)
        while classify(prepared).step.operation != p.Operation.WRITE_NONCE_TEMPORARY:
            prepared = assert_edge(prepared, classify(prepared).step)
        crashed = p.process_crash(prepared)
        terminal = classify(crashed)
        self.assertEqual(terminal.reason, "interrupted_registration_descriptor_lost")
        exploration.verify_exit(crashed, terminal, "process_crash_registration_prefix")
        self.assertEqual(exploration.exit_targets[terminal.reason], 1)
        exploration.verify_exit(crashed, terminal, "loss:ledger_file")
        self.assertIn(("loss:ledger_file", terminal.reason), exploration.failures)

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
        state = settle(close(state, decompress))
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

    def test_phase_decision_cuts_after_released_attempt(self):
        selected = select(enroll(owner_selected()))
        for role in p.PROFILE_SCRATCH:
            selected = complete_role(selected, role)
        released = release(selected)
        imaged = prepare(released)
        for action in (p.Action.INVENTORY, p.Action.READER, p.Action.IMAGE):
            imaged = act(imaged, action)
        self.assertEqual(phase(imaged).attempt, phase(released).attempt + 1)
        written = act(settle(act(imaged, p.Action.START)), p.Action.WRITE)
        corrected = act(swap(settle(act(written, p.Action.RETAIN_ORIGINAL))), p.Action.EXCHANGE)
        exploration = Exploration(released.restore_rule, None)
        for before, action in ((imaged, p.Action.START), (imaged, p.Action.ABANDON),
                               (written, p.Action.FORWARD), (corrected, p.Action.CORRECTED)):
            with self.subTest(action=action):
                pending = act(before, action)
                appended = assert_edge(pending, classify(pending).step)
                exploration.phase_decision_cuts(pending, appended, population="after release")
        self.assertEqual(len(exploration.decision_cuts), 12)
        self.assertEqual(sum(exploration.decision_cuts.values()), 12)
        print("after release decision cuts: four decisions, three cuts each", flush=True)

    def test_taint_suffix_commands_and_two_restarts(self, *, report=True):
        original = select(enroll(initial()))
        guarded = p.sampled_policy_violation(original)
        self.assertIsNone(guarded.readiness)
        self.assertEqual(set(guarded.policy_uncertain), {(role, 1) for role in p.PROFILE_SCRATCH})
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
        self.assertEqual(second_placements, 17)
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
                                generation=1, omit=p.Check.DISPOSE)
            held = settle(act(held, p.Action.RESOLVE_UNBOUND, role, generation=1))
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

    def test_overlapping_supervisor_requests_at_command_depth_five(self):
        start = select(enroll(initial()))
        pending = {start}
        visited = set(pending)
        traversed = 0
        adopted = set()
        overlapping = 0
        for _ in range(5):
            next_states = set()
            for state in pending:
                scopes = ((action, role) for role in p.PROFILE_SCRATCH
                          for action in (p.Action.REMOVE_PATHS, p.Action.REQUEST, p.Action.CLOSE, p.Action.ADOPT))
                for action, role in (*scopes, (p.Action.RETIRE_IMAGE, None)):
                    try:
                        step = plan(state, action, role)
                    except p.Refused:
                        continue
                    child = assert_edge(state, step)
                    if step.operation != p.Operation.WITHDRAW_RETIREMENT_READINESS:
                        child = settle(child)
                    traversed += 1
                    if action == p.Action.ADOPT:
                        adopted.add(role)
                    if sum(slot.request is not None for slot in child.scratches) > 1:
                        overlapping += 1
                    if child not in visited:
                        next_states.add(child)
            visited.update(next_states)
            pending = next_states
        self.assertEqual(adopted, set(p.PROFILE_SCRATCH))
        self.assertGreater(overlapping, 0)
        print(f"overlap depth=5 states={len(visited)} edges={traversed} "
              f"edges reaching overlapping requests={overlapping}", flush=True)

    def test_reregistration_exchange_and_restore(self):
        enrolled = enroll(initial())
        state = select(enrolled)
        for role in p.PROFILE_SCRATCH:
            state = complete_role(state, role)
        released = release(state)
        replacement = changed_directory(released, "custody", object_id="new custody", inode=999, final="")
        self.assertFalse(serves(replacement))
        self.assert_refused(replacement, p.Action.REREGISTER)
        self.assert_refused(replacement, p.Action.AUTHORIZE_REREGISTER, omit=p.Check.REREGISTER)
        planned = act(act(replacement, p.Action.AUTHORIZE_REREGISTER), p.Action.REREGISTER)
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
        self.assertEqual(classify(moved).reason, "awaiting_exchange_attestation")
        self.assertEqual(classify(changed_directory(moved, "live", final="")).reason,
                         "registered_nonce_missing_or_unverified")
        self.assert_refused(moved, p.Action.EXCHANGE, omit=p.Check.EXCHANGE)
        attested = act(moved, p.Action.EXCHANGE)
        self.assert_refused(attested, p.Action.FORWARD)
        corrected = settle(act(attested, p.Action.CORRECTED))
        self.assertEqual(p._directory(corrected, "live").system_identifier, "pg:stage")
        self.assertFalse(serves(corrected))

    def test_release_attestation_and_re_registration_scope(self):
        enrolled = enroll(initial())
        forward = forward_ready(enrolled)
        retained = settle(act(forward, p.Action.RETAIN_ORIGINAL))
        moved = settle(act(swap(retained), p.Action.EXCHANGE))
        for chosen, action in ((prepare(enrolled), p.Action.ABANDON),
                               (forward, p.Action.FORWARD), (moved, p.Action.CORRECTED)):
            state = settle(act(chosen, action))
            for role in p.PROFILE_SCRATCH:
                state = complete_role(state, role)
            for effect in (p.Action.RETIRE_IMAGE, p.Action.SEAL, p.Action.ACCOUNT):
                state = settle(act(state, effect))
            bindings = {item.role: item for item in fact(state, "prepared").data[1]}
            selected = fact(state, "selected").data[1]
            alternate = bindings["stage" if selected == "live" else "live"]

            def wrong_proof(observed, allocation):
                current = evidence(observed)
                return replace(current, attestations=tuple(
                    replace(item, allocation=allocation) if item.check == p.Check.RELEASE else item
                    for item in current.attestations))

            for allocation in (None, aid(alternate)):
                with self.assertRaisesRegex(p.Refused, "current_proof_required"):
                    p.begin(state, p.Action.RELEASE, wrong_proof(state, allocation), actor=p.Actor.SUPERVISOR)
            releasing = act(state, p.Action.RELEASE)
            self.assertEqual(phase(releasing).data[-1], aid(bindings[selected]))
            while classify(releasing).step:
                for allocation in (None, aid(alternate)):
                    self.assertEqual(p.reconcile(releasing, wrong_proof(releasing, allocation)).reason,
                                     "release_revalidation_required")
                releasing = assert_edge(releasing, classify(releasing).step)
            self.assertFalse(p.may_serve(releasing, wrong_proof(releasing, aid(alternate))))

            displaced = changed_directory(releasing, "live", inode=999, final="", object_id="other live")
            self.assertEqual(classify(displaced).reason, "selected_live_allocation_unproved")
            for choice in (p.Action.AUTHORIZE_REREGISTER, p.Action.REREGISTER):
                with self.assertRaisesRegex(p.Refused, "selected_live_allocation_unproved"):
                    plan(displaced, choice)
            self.assertFalse(serves(displaced))
            if selected == "live":
                other_stage = changed_directory(releasing, "stage", inode=999, final="", object_id="new stage")
                authorized = act(other_stage, p.Action.AUTHORIZE_REREGISTER)
                replaced = settle(act(authorized, p.Action.REREGISTER))
                self.assertTrue(serves(replaced))
                self.assertEqual(phase(replaced), phase(releasing))
            else:
                self.assertEqual(releasing.container.retained_intent, phase(releasing).attempt)
                self.assertTrue(serves(releasing))
                for roles in (("custody",), ("stage",), ("custody", "stage")):
                    changed = releasing
                    for number, role in enumerate(roles, 999):
                        changed = changed_directory(changed, role, inode=number, final="",
                                                    object_id="replacement:" + role)
                    self.assertFalse(serves(changed))
                    for choice in (p.Action.AUTHORIZE_REREGISTER, p.Action.REREGISTER):
                        with self.assertRaisesRegex(p.Refused, "fully_released_replacement_required"):
                            plan(changed, choice)

    def test_post_release_nonce_continuation(self):
        for start in (initial(), owner_selected()):
            self.check_post_release_nonce_continuation(start)

    def test_reregistration_refuses_surviving_nonce_paths(self):
        selected = select(enroll(owner_selected()))
        for role in p.PROFILE_SCRATCH:
            selected = complete_role(selected, role)
        released = release(selected)
        changed = changed_directory(released, "custody", object_id="replacement", inode=999, final="")
        authorized = act(changed, p.Action.AUTHORIZE_REREGISTER)
        prefix = act(authorized, p.Action.REREGISTER)
        seen = set()
        while classify(prefix).step is not None:
            item = p._directory(prefix, "custody")
            present = "final" if item.final else "temporary" if item.temporary else None
            if present is not None and present not in seen:
                seen.add(present)
                rolled = p.rollback_ledger_document(prefix, ledger=changed.ledger, policy_log=changed.policy_log)
                self.assertEqual(classify(rolled).reason, "directory_continuity_unproved", present)
                with self.assertRaisesRegex(p.Refused, "nonce_present_without_registration_intent"):
                    plan(rolled, p.Action.AUTHORIZE_REREGISTER)
                with self.assertRaisesRegex(p.Refused, "nonce_present_without_registration_intent"):
                    plan(rolled, p.Action.REREGISTER)
            prefix = assert_edge(prefix, classify(prefix).step)
        self.assertEqual(seen, {"temporary", "final"})
        self.assertTrue(serves(prefix))

    def check_post_release_nonce_continuation(self, start):
        state = select(enroll(start))
        for role in p.PROFILE_SCRATCH:
            state = complete_role(state, role)
        released = release(state)
        resume = start.resume_interrupted_nonce_registration
        for role in ("custody", "stage"):
            replaced = changed_directory(released, role, object_id="new " + role, inode=999, final="")
            authorized = act(replaced, p.Action.AUTHORIZE_REREGISTER)
            planned = act(authorized, p.Action.REREGISTER)
            self.assertEqual(classify(planned).step.operation, p.Operation.BEGIN_NONCE_REGISTRATION)
            reacquired = p.process_crash(planned)
            if not resume:
                self.assertEqual(classify(reacquired).reason, descriptor_loss_reason(role))
            for state in (planned, reacquired) if resume else (planned,):
                step = classify(state).step
                self.assertEqual(step.operation, p.Operation.BEGIN_NONCE_REGISTRATION)
                missing = evidence(state, omit=p.Check.PREPARE)
                self.assertEqual(p.reconcile(state, missing).reason, "registration_preflight_revalidation_required")
                with self.assertRaisesRegex(p.Refused, "registration_preflight_revalidation_required"):
                    p.apply(state, step, actor=p.Actor.SUPERVISOR, evidence=missing)
                self.assertTrue(serves(settle(state)))
            while classify(planned).step.operation != p.Operation.MARK_REGISTERED:
                planned = assert_edge(planned, classify(planned).step)
            self.assertEqual(check_rollback(planned, authorized),
                             ("trace-detected", "directory_continuity_unproved"))
            for interrupt in (p.process_crash, lambda state: p.host_restart(state, 1)):
                recovered = settle(interrupt(planned))
                self.assertEqual(serves(recovered), resume)
                if resume:
                    self.assertEqual(phase(recovered), phase(released))
                    self.assertEqual(fact(recovered, "re_registration"), fact(planned, "re_registration"))
                else:
                    self.assertEqual(classify(recovered).reason, descriptor_loss_reason(role))

    def test_codec_and_session_contract(self, *, report=True):
        state = enroll(initial())
        state = act(state, p.Action.PREPARE)
        crash_placements = 0
        release_ops = set()
        while classify(state).step:
            step = classify(state).step
            state = assert_edge(state, step)
            if state.nonce_sync:
                crashed = p.process_crash(state)
                self.assertEqual(crashed.container, state.container)
                self.assertEqual(crashed.ledger, state.ledger)
                self.assertIsNone(crashed.nonce_sync)
                with self.assertRaises(p.Refused):
                    p.apply(crashed, classify(state).step, actor=p.Actor.SUPERVISOR)
                self.assertEqual(classify(crashed).reason, descriptor_loss_reason(step.role))
                self.assertEqual(classify(p.process_crash(crashed)).reason,
                                 descriptor_loss_reason(step.role))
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
        for observation in (None, directory(p.PROFILE_SCRATCH[1], 2),
                            replace(directory(role, 2), inode=0)):
            with self.assertRaises(p.Refused):
                p.apply(rebooted, step, actor=p.Actor.OWNER_TOOL, opened=observation,
                        evidence=evidence(rebooted, lock=p.LockMode.EXCLUSIVE))
        observation = replace(directory(role, 2), object_id="actual-observed-directory")
        opened = p.apply(rebooted, step, actor=p.Actor.OWNER_TOOL, opened=observation,
                        evidence=evidence(rebooted, lock=p.LockMode.EXCLUSIVE))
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
                self.assertIn(old, source)
                changed = source.replace(old, new, 1)
                if name == "release_accepts_image_recheck":
                    raw = "release and not _release_projection_proved(state, evidence, head)"
                    self.assertIn(raw, changed)
                    changed = changed.replace(raw, "release and not _has(state, evidence, Check.IMAGE)", 1)
                module = types.ModuleType("_gateb_counterfactual")
                sys.modules[module.__name__] = module
                try:
                    exec(compile(changed, name, "exec"), module.__dict__)
                    p = module
                    if scenario == "written_selection_proofs":
                        self.check_written_selection_mutation(name, sha256(changed.encode()).hexdigest())
                        continue
                    with self.assertRaises((Counterexample, AssertionError)) as caught:
                        mutation_probe(self, scenario)
                    if scenario == "recorded_proof_sweep":
                        self.assertIn("recorded digest substitute", str(caught.exception))
                    print(f"mutation {name} {sha256(changed.encode()).hexdigest()} caught "
                          f"{str(caught.exception).splitlines()[0]}", flush=True)
                finally:
                    p = original
                    del sys.modules[module.__name__]

    def check_written_selection_mutation(self, name, digest):
        actions = ((p.Action.CORRECTED,) if name.startswith("corrected_")
                   else (p.Action.FORWARD, p.Action.CORRECTED))
        for action in actions:
            for observation in ("no target write", "unknown target write"):
                for cut in (p.Operation.APPEND_PHASE_INTENT, p.Operation.PROJECT_SELECTED_AUTHORITY):
                    if ("append" in name and cut != p.Operation.APPEND_PHASE_INTENT
                            or name.startswith("raw_") and cut != p.Operation.PROJECT_SELECTED_AUTHORITY):
                        continue
                    with self.assertRaises(AssertionError) as caught:
                        self.test_written_selection_proofs_at_append_and_projection(
                            probe=(action, observation, cut))
                    self.assertIn(f"{action.name}/{observation}/{cut.value}/", str(caught.exception))
        print(f"mutation {name} {digest} caught at all applicable written-selection cuts", flush=True)


def mutation_probe(test, scenario):
    if scenario in ROUND_11_PROBES:
        getattr(test, ROUND_11_PROBES[scenario])()
        return
    if scenario == "started_boundary":
        test.test_no_write_boundary_round4_state_307()
    elif scenario == "registered_restart":
        test.test_od6_accepted_residual_registered_identity_across_restart()
    elif scenario == "prebarrier_restart":
        test.test_prebarrier_crash_and_restart_allow_projection_or_exact_rescission()
    elif scenario == "pre_nonce_intent":
        test.test_registration_intent_separates_untouched_and_exposed_roles()
    elif scenario == "resumed_nonce":
        test.test_resumed_nonce_preflight_and_syncs()
    elif scenario == "released_nonce":
        test.test_post_release_nonce_continuation()
    elif scenario == "disposition_projection":
        test.test_project_owner_disposition_before_readiness()
    elif scenario == "release_scope":
        test.test_release_attestation_and_re_registration_scope()
    elif scenario == "supervisor_first":
        test.test_supervisor_records_before_owner_projection()
    elif scenario == "lifecycle_lock":
        test.test_lifecycle_exclusion_at_readiness_and_use()
    elif scenario == "gate_c_reasons":
        test.test_reregistration_exchange_and_restore()
    elif scenario == "policy_around_move":
        test.test_policy_incident_around_observed_slot_move()
    elif scenario == "classification":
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
                                generation=1, omit=p.Check.DISPOSE)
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
        for changes in (dict(object_id="recreated"), dict(object_id="")):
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
        changed = changed_directory(prepared, "live", object_id="same-fs-replacement", inode=999, final="")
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
        # Keep a deliberately replayed marker for these local predicate probes.
        # The owner normally withdrew it before publishing the policy incident.
        tainted = replace(tainted, readiness=ready.readiness)
        slot = p._slot(tainted, role)
        if scenario == "tainted_successor":
            # Global unresolved-taint refusal masks this local predicate.
            test.assertFalse(p._fresh_generation(slot, 1, tainted.boot, tainted.readiness, set()))
        elif scenario == "host_ready_taint":
            # All mappings and owner marker still match after the sampler.
            test.assertFalse(p._host_ready(tainted))
        else:
            decision = p._retirement(tainted, p._history(tainted.ledger), slot, 1, evidence(tainted))
            test.assertIsNotNone(decision)
            test.assertEqual(decision.reason, "bound_scratch_requires_explicit_disposition")


_SKIP_PROOF = '    _require(check in (None, Check.FORWARD, Check.CORRECTED)'

ROUND_11_PROBES = {
    "written_selection_proofs": "test_written_selection_proofs_at_append_and_projection",
    "selection_proof_identity": "test_phase_intent_selection_proof_identity",
    "abandon_projection_proof": "test_abandon_proof_at_append_and_projection",
    "begin_scoped_selection": "test_begin_records_scoped_selection_proof",
    "recorded_proof_sweep": "test_recorded_proof_substitution_sweep",
    "recorded_proof_scope": "test_recorded_proof_scope_mismatch",
    "recorded_proof_attempt": "test_recorded_proof_attempt_scope",
    "release_projection_proofs": "test_release_and_terminal_projection_proof_identity",
    "intent_command_refusal": "test_phase_intent_refuses_bound_owner_disposition",
    "intent_prefix": "test_phase_intent_older_ledger_prefix_holds",
    "intent_missing": "test_phase_intent_missing_after_raw_append_holds",
    "unknown_scope": "test_first_write_unknown_outside_dependency",
    "unknown_required": "test_first_write_unknown_and_positive_absence",
    "unknown_policy_recovery": "test_unknown_allows_policy_incident_recovery",
    "unknown_boot_recovery": "test_unknown_allows_enrolled_boot_recovery",
    "unknown_disposition": "test_unknown_allows_unavailable_scratch_disposition",
    "rescind_write_absence": "test_rescind_requires_positive_write_absence",
    "surviving_nonce": "test_reregistration_refuses_surviving_nonce_paths",
}

MUTATIONS = (
    ("recorded_rows_ignore_attempt", "recorded_proof_attempt",
     '    local = (history.attempt if attempt == head_attempt and history.head else\n'
     '             tuple(item for item in rows if item.attempt == attempt))',
     '    local = rows'),
    ("recorded_rows_follow_effective_phase", "recorded_proof_attempt",
     '    if attempt is None:\n        attempt = head_attempt',
     '    attempt = head_attempt'),
    ("first_matching_attestation", "written_selection_proofs",
     '    digests = set(matching)\n    if len(digests) > 1:\n'
     '        raise _ProofRefused("conflicting_attestations")\n    return digests.pop() if digests else ""',
     '    return next(matching, "")'),
    ("release_scope_fails_open", "recorded_proof_scope",
     '    if check == Check.RELEASE and row is not None and row.data[-1] != allocation:\n'
     '        raise _ProofRefused("recorded_proof_scope_mismatch")',
     '    if check == Check.RELEASE and row is not None and row.data[-1] != allocation:\n        return None'),
    ("remove_scope_fails_open", "recorded_proof_scope",
     '    if check == Check.REMOVE and row is not None and row.data[1] != generation:\n'
     '        raise _ProofRefused("recorded_proof_scope_mismatch")',
     '    if check == Check.REMOVE and row is not None and row.data[1] != generation:\n        return None'),
    ("image_ignores_recorded_digest", "recorded_proof_sweep",
     '    Check.IMAGE: ("image", -1),\n', ''),
    ("retain_ignores_recorded_digest", "recorded_proof_sweep",
     '    Check.RETAIN: ("retain_original", -1),\n', ''),
    ("projected_release_ignores_recorded_digest", "recorded_proof_sweep",
     "        if not _has(state, evidence, Check.RELEASE, allocation=release_aid):",
     "        if not _proof(state, evidence, Check.RELEASE, allocation=release_aid):"),
    ("first_ignores_recorded_digest", "recorded_proof_sweep",
     '        if rows and rows[0].kind == "enrolled":\n            return rows[0].data[-1]',
     '        if rows and rows[0].kind == "enrolled":\n            return None'),
    ("apply_ignores_recorded_digest", "recorded_proof_sweep",
     "        for proof in step.recorded_proofs:", "        for proof in ():"),
    ("abandon_ignores_attempt", "abandon_projection_proof",
     "                 and item.attempt == attempt\n", ""),
    ("begin_records_unscoped_selection_proof", "begin_scoped_selection",
     "        proof = _checked_proof(state, evidence, check, selection=scope)",
     "        proof = _checked_proof(state, evidence, check)"),
    ("raw_abandon_accepts_different_digest", "abandon_projection_proof",
     "        elif head.kind == Phase.SELECTED and not _phase_intent_proved(state, evidence):",
     "        elif head.kind == Phase.SELECTED and not _proof(state, evidence, Check.ABANDON, attempt=head.attempt):"),
    ("raw_abandon_accepts_omitted_digest", "abandon_projection_proof",
     "        elif head.kind == Phase.SELECTED and not _phase_intent_proved(state, evidence):",
     "        elif head.kind == Phase.SELECTED and _proof(state, evidence, Check.ABANDON, attempt=head.attempt)"
     " and not _phase_intent_proved(state, evidence):"),
    ("pending_abandon_accepts_omitted_digest", "abandon_projection_proof",
     "        proved = _phase_intent_proved(state, evidence)",
     "        proved = (_phase_intent_proved(state, evidence)"
     " or intent.kind == Phase.SELECTED and not _has(state, evidence, Check.ABANDON))"),
    ("pending_abandon_ignores_withdrawal_at_apply", "abandon_projection_proof",
     '        _require(_phase_intent_proved(state, evidence), "phase_intent_revalidation_required")',
     '        _require(intent.kind == Phase.SELECTED or _phase_intent_proved(state, evidence),'
     ' "phase_intent_revalidation_required")'),
    ("raw_abandon_ignores_withdrawal_at_apply", "abandon_projection_proof",
     '        _require(_phase_intent_proved(state, evidence), "selection_revalidation_required")', "        pass"),
    ("raw_release_accepts_different_proof", "release_projection_proofs",
     "    return _has(state, evidence, Check.RELEASE, allocation=row.data[-1])",
     "    return bool(_proof(state, evidence, Check.RELEASE, allocation=row.data[-1]))"),
    ("raw_terminal_accepts_different_proof", "release_projection_proofs",
     "        if not _has(state, evidence, Check.TERMINAL):",
     "        if not _proof(state, evidence, Check.TERMINAL):"),
    ("raw_release_ignores_withdrawal_at_apply", "release_projection_proofs",
     '        _require(_release_projection_proved(state, evidence, effective_phase(state)),\n'
     '                 "release_revalidation_required")', "        pass"),
    ("raw_terminal_ignores_withdrawal_at_apply", "release_projection_proofs",
     '        _require(head is not None and _has(state, evidence, Check.TERMINAL),\n'
     '                 "de_enrollment_proof_required")', "        pass"),
    ("written_selection_accepts_different_digest", "written_selection_proofs",
     "    current = _checked_proof(state, evidence, check, selection=scope)",
     "    current = _proof(state, evidence, check, selection=scope)"),
    ("written_selection_accepts_omitted_digest", "written_selection_proofs",
     "    current = _checked_proof(state, evidence, check, selection=scope)",
     "    current = _checked_proof(state, evidence, check, selection=scope) or row.data[-1]"),
    ("raw_written_projection_accepts_different_digest", "written_selection_proofs",
     "            if not proofs:\n                return _hold(\"selection_revalidation_required\")",
     "            scope = _selection_scope(history, Check(head.data[0]), head.data[1], head.attempt, head.data[2])\n"
     "            if not proofs and not _proof(state, evidence, Check(head.data[0]), selection=scope):\n"
     "                return _hold(\"selection_revalidation_required\")"),
    ("written_selection_ignores_attempt", "written_selection_proofs",
     "                 and item.selection == selection",
     "                 and (item.selection == selection or (item.selection is not None and selection is not None\n"
     "                      and replace(item.selection, attempt=selection.attempt) == selection))"),
    ("written_selection_ignores_write", "written_selection_proofs",
     "                 and item.selection == selection",
     "                 and (item.selection == selection or (item.selection is not None and selection is not None\n"
     "                      and replace(item.selection, write_digest=selection.write_digest) == selection))"),
    ("written_selection_ignores_allocation", "written_selection_proofs",
     "                 and item.selection == selection",
     "                 and (item.selection == selection or (item.selection is not None and selection is not None\n"
     "                      and replace(item.selection, allocation=selection.allocation) == selection))"),
    ("written_append_ignores_withdrawal_at_apply", "written_selection_proofs",
     '        _require(bool(proofs) and proofs == step.selection_proofs, reason)',
     '        _require(step.operation == Operation.APPEND_PHASE_INTENT\n'
     '                 or (bool(proofs) and proofs == step.selection_proofs), reason)'),
    ("raw_written_projection_ignores_withdrawal_at_apply", "written_selection_proofs",
     '        _require(bool(proofs) and proofs == step.selection_proofs, reason)',
     '        _require(step.operation == Operation.PROJECT_SELECTED_AUTHORITY\n'
     '                 or (bool(proofs) and proofs == step.selection_proofs), reason)'),
    ("corrected_ignores_exchange_proof", "written_selection_proofs",
     "    move = _checked_proof(state, evidence, Check.EXCHANGE, selection=scope)",
     "    move = exchange.data[-1]"),
    ("corrected_ignores_retained_original_proof", "written_selection_proofs",
     "    original = _checked_proof(state, evidence, Check.RETAIN, selection=scope)",
     "    original = retained.data[-1]"),
    ("corrected_ignores_forensic_guard_proof", "written_selection_proofs",
     "    guard = _checked_proof(state, evidence, Check.FORENSIC_GUARD, selection=scope)",
     '    guard = _checked_proof(state, evidence, Check.FORENSIC_GUARD, selection=scope) or "unchecked"'),
    ("corrected_allows_changed_guard_at_apply", "written_selection_proofs",
     '        _require(bool(proofs) and proofs == step.selection_proofs, reason)',
     '        _require(bool(proofs) and proofs[:3] == step.selection_proofs[:3], reason)'),
    ("accept_different_selection_proof", "selection_proof_identity",
     "return _has(state, evidence, Check(intent.data[0]))",
     "return bool(_proof(state, evidence, Check(intent.data[0]), attempt=intent.attempt))"),
    ("allow_commands_during_intent", "intent_command_refusal",
     '    _require(state.container.phase_intent is None or action == Action.RESOLVE_UNBOUND,\n'
     '             "protocol_not_settled")\n', ""),
    ("ignore_intent_prefix_mismatch", "intent_prefix",
     '        if ledger.tail != intent.previous and tip != intent:\n'
     '            return "phase_intent_prefix_unproved"', "        pass"),
    ("ignore_missing_phase_intent", "intent_missing",
     '            return "phase_intent_missing_after_append"', "            return None"),
    ("global_unknown_write_hold", "unknown_scope",
     """    if container.migration_writes is None and (
        (intent is not None and (intent.kind == Phase.STARTED or intent.data[0] == Check.ABANDON))
        or head is not None and (
            (head.kind == Phase.PREPARED and history.fact("prepared_settled") is not None)
            or (head.kind == Phase.STARTED and history.fact("migration_write") is None))
    ):""",
     '    if container.migration_writes is None and history.fact("migration_write") is None:'),
    ("unknown_write_is_absence", "unknown_required",
     '        return _hold("migration_write_observation_unknown")', "        pass"),
    ("unknown_blocks_written_selection", "unknown_required",
     '(intent is not None and (intent.kind == Phase.STARTED or intent.data[0] == Check.ABANDON))',
     'intent is not None'),
    ("unknown_allows_raw_no_write_selection", "unknown_required",
     '(intent is not None and (intent.kind == Phase.STARTED or intent.data[0] == Check.ABANDON))',
     '(intent is not None and intent.kind == Phase.STARTED)'),
    ("unknown_blocks_owner_policy_projection", "unknown_policy_recovery",
     '    if action == Action.PROJECT_POLICY:\n',
     '    if action == Action.PROJECT_POLICY:\n'
     '        _require(state.container.migration_writes is not None, "durable_state_unverified")\n'),
    ("unknown_blocks_policy_invalidation", "unknown_policy_recovery",
     '    policy = _policy_step(state, evidence)',
     '    if state.policy_guard and state.container.migration_writes is None:\n'
     '        return _hold("migration_write_observation_unknown")\n'
     '    policy = _policy_step(state, evidence)'),
    ("unknown_blocks_owner_boot", "unknown_boot_recovery",
     '        return _boot(state, evidence)',
     '        if state.container.migration_writes is None:\n'
     '            return _hold("migration_write_observation_unknown")\n'
     '        return _boot(state, evidence)'),
    ("unknown_blocks_owner_disposition", "unknown_disposition",
     '    if action == Action.DISPOSE:\n',
     '    if action == Action.DISPOSE:\n'
     '        _require(state.container.migration_writes is not None, "durable_state_unverified")\n'),
    ("unknown_blocks_exact_disposition_projection", "unknown_disposition",
     '            return _continue(state, "project_owner_disposition", _append(',
     '            if state.container.migration_writes is None:\n'
     '                return _hold("migration_write_observation_unknown")\n'
     '            return _continue(state, "project_owner_disposition", _append('),
    ("rescind_accepts_unknown_write", "rescind_write_absence",
     'state.container.migration_writes == () and _rescission_prefix(state, history)',
     '_rescission_prefix(state, history)'),
    ("reregister_with_surviving_nonce", "surviving_nonce",
     '        _require(all(not item.final and not item.temporary for item in scope[1]),\n'
     '                 "nonce_present_without_registration_intent")\n', ""),
    ("abandon_after_started", "started_boundary",
     "head.kind == Phase.PREPARED and not history.fact(Phase.STARTED)",
     'head.kind in (Phase.PREPARED, Phase.STARTED) and not history.fact("migration_write")'),
    ("registered_needs_descriptor", "registered_restart",
     "        if not _registered(directory, binding):",
     "        if not _same_object(state, directory, binding.object_id, binding.descriptor_session) or not _registered(directory, binding):"),
    ("skip_registered_protection_identity", "registered_restart",
     "            and directory.protection_identity == binding.protection_identity\n", ""),
    ("allow_absent_inode_generation", "registered_restart",
     "            and directory.inode_generation == binding.inode_generation",
     "            and (directory.inode_generation == -1 or directory.inode_generation == binding.inode_generation)"),
    ("ignore_unequal_inode_generation", "registered_restart",
     "            and directory.inode_generation == binding.inode_generation", ""),
    ("require_old_descriptor_for_rescission", "prebarrier_restart",
     "    if rescinding and intent is None:\n        return None\n", ""),
    ("allow_preintent_persistent_reacquisition_by_default", "pre_nonce_intent",
     "            if not state.resume_interrupted_nonce_registration:",
     "            if intent is not None and not state.resume_interrupted_nonce_registration:"),
    ("allow_unexplained_nonce_before_intent", "pre_nonce_intent",
     """    if intent is None and (directory.final or directory.temporary):
        return "nonce_present_without_registration_intent"
""", ""),
    ("fresh_registration_skips_preflight", "released_nonce",
     "    if intent is None:\n        if not _has(state, evidence, Check.PREPARE):",
     "    if intent is None:\n        if False:"),
    ("begin_at_use_skips_preflight", "released_nonce",
     "    if step.operation in (Operation.BEGIN_NONCE_REGISTRATION, Operation.RESUME_NONCE_REGISTRATION):",
     "    if step.operation == Operation.RESUME_NONCE_REGISTRATION:"),
    ("od7_admits_exposed_scratch", "pre_nonce_intent",
     "        elif intent is not None:\n            return \"interrupted_scratch_registration_descriptor_lost\"",
     "        elif intent is not None and not state.resume_interrupted_nonce_registration:\n"
     "            return \"interrupted_scratch_registration_descriptor_lost\""),
    ("od7_accepts_same_session_object_change", "pre_nonce_intent",
     " or directory.object_id != object_id", ""),
    ("scratch_loss_mislabeled_terminal", "pre_nonce_intent",
     'return "interrupted_scratch_registration_descriptor_lost"',
     'return "interrupted_registration_descriptor_lost"'),
    ("resume_enabled_by_default", "pre_nonce_intent",
     "scratch_roles: tuple[str, ...] = PROFILE_SCRATCH,\n                  resume_interrupted_nonce_registration: bool = False",
     "scratch_roles: tuple[str, ...] = PROFILE_SCRATCH,\n                  resume_interrupted_nonce_registration: bool = True"),
    ("resume_skips_preflight", "resumed_nonce",
     '        if not _has(state, evidence, Check.PREPARE):\n'
     '            return _hold("registration_preflight_revalidation_required")\n'
     '        return _continue(state, "resume_nonce_registration",',
     '        return _continue(state, "resume_nonce_registration",'),
    ("resume_at_use_skips_preflight", "resumed_nonce",
     "    if step.operation in (Operation.BEGIN_NONCE_REGISTRATION, Operation.RESUME_NONCE_REGISTRATION):",
     "    if step.operation == Operation.BEGIN_NONCE_REGISTRATION:"),
    ("resume_keeps_old_syncs", "resumed_nonce",
     "directory.object_id, state.descriptor_session), nonce_sync=None), binding.role)",
     "directory.object_id, state.descriptor_session), nonce_sync=state.nonce_sync), binding.role)"),
    ("resume_ignores_generation", "resumed_nonce",
     "            and directory.inode_generation == binding.inode_generation", ""),
    ("readiness_required_for_disposition_projection", "disposition_projection",
     "if attempt and not any(row.kind",
     "if state.readiness and attempt and not any(row.kind"),
    ("disposition_projection_skips_clean_sample", "disposition_projection",
     "if evidence.lifecycle_lock is LockMode.SHARED and not evidence.policy_sample_clean:",
     "if False:"),
    ("disposition_projection_skips_enrollment", "disposition_projection",
     "            enrollment = _enrollment(state, evidence)\n            if enrollment is not None:\n"
     "                return enrollment\n", ""),
    ("replacement_ignores_retained_original", "release_scope",
     "and _closed_all(state, history) and not state.container.retained_intent",
     "and _closed_all(state, history)"),
    ("rename_started_window_to_generic", "started_boundary",
     'return _hold("started_before_first_write_restart_requires_disposition")',
     'return _hold("bound_scratch_requires_explicit_disposition")'),
    ("drop_selected_live_replacement_reason", "release_scope",
     'return "selected_live_allocation_unproved"', 'return "directory_continuity_unproved"'),
    ("release_ignores_attested_allocation", "release_scope",
     "                 and item.allocation == allocation\n", ""),
    ("drop_supervisor_witness_after_crash", "supervisor_first",
     'return _hold("supervisor_policy_incident_awaiting_owner_projection")',
     "return None"),
    ("apply_without_lock", "lifecycle_lock",
     '    _require(_lifecycle_held(state, evidence, actor), "lifecycle_lock_required")\n'
     '    if actor == Actor.SUPERVISOR:\n        _require(step.lifecycle_session',
     '    if actor == Actor.SUPERVISOR:\n        _require(step.lifecycle_session'),
    ("apply_after_reacquisition", "lifecycle_lock",
     '        _require(step.lifecycle_session == evidence.lifecycle_session, "supervisor_lifecycle_session_changed")\n',
     ''),
    ("resume_without_next_sample", "supervisor_first",
     'if evidence.lifecycle_lock is LockMode.SHARED and not evidence.policy_sample_clean:',
     'if False:'),
    ("mask_moved_arrangement", "gate_c_reasons",
     "    moved = exchange_window and _observed_move(state, history)", "    moved = False"),
    ("dispose_requires_original_slots", "policy_around_move",
     "        allocation = _allocation_check(state, history, moved=moved)",
     "        allocation = _allocation_check(state, history)"),
    ("dispose_skips_moved_identity", "policy_around_move",
     "        allocation = _allocation_check(state, history, moved=moved)",
     "        allocation = None"),
    ("dispose_accepts_move_before_retention", "policy_around_move",
     "        moved = _exchange_window(history) and _observed_move(state, history)",
     "        moved = _observed_move(state, history)"),
    ("exchange_ignores_unresolved_taint", "policy_around_move",
     """and _allocation_check(state, history, moved=True) is None and not any(
                     g.tainted and g.number not in _resolved(state, slot.role)
                     for slot in state.scratches for g in slot.generations)""",
     "and _allocation_check(state, history, moved=True) is None"),
    ("unclassified_hold", "classification", "return Decision(Outcome.HOLD, reason)",
     'return Decision("unclassified", reason)'),
    *((name, probe, _SKIP_PROOF, _SKIP_PROOF.replace("check in", f"action == Action.{action} or check in"))
      for name, probe, action in (
          ("no_first_enrollment_proof", "enroll", "ENROLL"), ("no_new_attempt_proof", "prepare", "PREPARE"),
          ("no_selection_proof", "select", "ABANDON"), ("no_release_proof", "release", "RELEASE"),
          ("no_unbound_owner_proof", "resolve", "RESOLVE_UNBOUND"),
          ("no_exchange_sync_proof", "exchange", "EXCHANGE"),
          ("no_reregistration_proof", "reregister", "AUTHORIZE_REREGISTER"))),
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
    ("inode_alone", "nonce", " and (not directory.object_id or directory.object_id != object_id)", " and False"),
    ("replay_registered_nonce", "nonce",
     '        if not _registered(directory, binding):\n            return "registered_nonce_missing_or_unverified"',
     '        pass'),
    ("ignore_missing_ledger", "missing_ledger", "    if reason:\n        return _hold(reason)\n    if not (_lifecycle_held",
     """    if reason == "ledger_missing_or_chain_broken":
        return Decision(Outcome.PROCEED, "ignore_lost_ledger")
    if reason:
        return _hold(reason)
    if not (_lifecycle_held"""),
    ("ignore_recorded_restore", "restore", '    if state.restore_events:\n        return "owner_restore_pending_provenance"\n', ""),
    ("reconcile_without_advancing", "advance", "_step(state, operation, after, role)",
     "_step(state, operation, state, role)"),
    ("release_accepts_image_recheck", "release_prefix",
     "_has(state, evidence, Check.RELEASE, allocation=release_aid)", "_has(state, evidence, Check.IMAGE)"),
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
    ("lose_session_sync", "sync",
     "return replace(state, scratches=scratches, nonce_sync=None, policy_sample=None,\n"
     "                   descriptor_session=state.descriptor_session + 1)",
     "return state"),
    ("ignore_taint_field_loss", "taint",
     '            if ref in observed and not generation.tainted and not incomplete:\n                return "taint_manifest_field_missing"\n', ""),
    ("lost_registration_session", "resumed_nonce",
     "            and state.descriptor_session == session", ""),
    ("retire_with_missing_selected_journal", "selected_journal",
     "and settled.data == (head.digest,) and _has_active_fences(state, head))",
     "and settled.data == (head.digest,))"),
    ("clear_policy_before_witness", "taint", "    witness = next",
     """    if state.policy_guard:
        return _continue(state, "clear_policy_guard", replace(state, policy_guard=False))
    witness = next"""),
    ("bindings_uses_filesystem_only", "reattest_binding", "if b.role == role and _aid_location(directory, b)), None)",
     "if b.role == role and directory.filesystem == b.filesystem), None)"),
)
