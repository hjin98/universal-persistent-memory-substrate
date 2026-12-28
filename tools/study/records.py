"""Shared study file format and deterministic sampling."""
from __future__ import annotations

import hashlib
import json
import os
import random
from pathlib import Path
from tempfile import NamedTemporaryFile

VERSION = "study/5"
LANGUAGES = ("en", "zh", "mixed")
CLASSES = ("orientation", "recall", "explanation", "decision_basis", "mutating_command")


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"),
                      allow_nan=False).encode()


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def rng(seed, label):
    # Named streams prevent draws by another stage from changing this sample.
    if type(seed) is not int:
        raise ValueError("an integer seed is required")
    return random.Random(int(digest([seed, label]), 16))


def write(path, value):
    write_bytes(path, canonical(value) + b"\n")


def write_bytes(path, raw):
    """Publish complete bytes at an exclusive slot in the same directory."""
    path = Path(path)
    with NamedTemporaryFile(dir=path.parent, prefix=".pending-", delete=False) as stream:
        pending = Path(stream.name)
        try:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
            os.link(pending, path)
        finally:
            pending.unlink()


def read(path):
    return parse_packet(Path(path).read_bytes())


def unique_index(rows, identity, label):
    """Index a packet in supplied order, refusing missing or repeated identities."""
    indexed = {}
    for row in rows:
        key = identity(row)
        parts = key if isinstance(key, tuple) else (key,)
        if not parts or any(type(part) not in (str, int) or part == "" for part in parts):
            raise ValueError(f"invalid {label} identity")
        if key in indexed:
            raise ValueError(f"duplicate {label} identity")
        indexed[key] = row
    return indexed


def parse_packet(raw):
    def object_fields(pairs):
        fields = dict(pairs)
        if len(fields) != len(pairs):
            raise ValueError("duplicate JSON field")
        return fields

    return json.loads(raw, object_pairs_hook=object_fields)


def stratified(rows, fields, *, seed, size=None, fraction=None):
    """Sample without replacement, in stable input order, covering every nonempty stratum."""
    groups = {}
    for index, row in enumerate(rows):
        groups.setdefault(tuple(row[field] for field in fields), []).append(index)
    if (size is None) == (fraction is None):
        raise ValueError("choose fixed size or fraction")
    randomizer = rng(seed, ["sample", list(fields)])
    if size is not None:
        if type(size) is not int or not len(groups) <= size <= len(rows):
            raise ValueError("sample size cannot cover the population and strata")
        selected = [randomizer.choice(groups[key]) for key in sorted(groups)]
        remaining = sorted(set(range(len(rows))) - set(selected))
        selected += randomizer.sample(remaining, size - len(selected))
    else:
        import math

        if not 0 < fraction <= 1:
            raise ValueError("invalid sampling fraction")
        selected = []
        for key in sorted(groups):
            group = groups[key]
            selected += randomizer.sample(group, math.ceil(fraction * len(group)))
    return {"seed": seed, "fields": fields, "population_digest": digest(rows),
            "indices": sorted(selected), "population": len(rows),
            "items": [rows[index] for index in sorted(selected)]}


# Evidence 1.90 §7 and W-28, D4 0.86 §24 R-10. Two record kinds, told apart by `kind`. A general record (`evidence`)
# carries its caller's claim tuple and nothing about deployment protection; it never qualifies as W-28 evidence. A
# protection record (`protection_evidence`) generates its whole claim tuple from the observed `upms status`
# protection object and the case's final result. Without that object it is an explicit unobserved gap. Caller
# prose is kept apart in `caller_input`, attributed and unvalidated, outside the claim tuple.
# `unknown`: the protection could not be checked (core 6.35 §12.7).
_ROWS = {"replica", "verified_off_machine", "declared_only", "none", "unknown"}
_DURABLE = "No acknowledged commit is lost when the primary node is lost (D4 §24 R-10)"
_WITHOUT_REPLICA = "Without a synchronized data replica, node-loss durability is not claimed (D4 §24 R-10)"
_UNOBSERVED = "The node-loss claim follows an observed `upms status` protection state (D4 §24 R-10)"
_CLAIM_SCOPE = "The claim covers loss of the primary node only while the data replica stays bound and synchronized"
_CALLER = "caller-supplied text, not validated and not part of this record's claim"
_SHARED = ("build_hashes", "profile_revision", "configuration_revision", "dependency_hashes", "fixture_seeds",
           "mutants", "executed", "failpoint_fired")


def _final(result, mutants, executed, failpoint_fired):
    if result not in {"pass", "fail", "gap"}:
        raise ValueError("invalid evidence result")
    gap = not executed or failpoint_fired is False or not mutants or any(
        status != "killed" for status in mutants.values())
    return "gap" if gap else result


def evidence(*, subject, property, oracle, result, limitations, build_hashes, profile_revision,
             configuration_revision, fixture_seeds, mutants, executed, failpoint_fired, dependency_hashes=None):
    """A general record: the caller's (subject, property, oracle, result, limitations). Not W-28 evidence."""
    if not (isinstance(subject, str) and subject and isinstance(property, str) and property):
        raise ValueError("a general record names its subject and property")
    return {"kind": "general", "subject": subject, "property": property, "oracle": oracle,
            "result": _final(result, mutants, executed, failpoint_fired), "observed_result": result,
            "limitations": limitations, "build_hashes": build_hashes,
            "profile_revision": profile_revision, "configuration_revision": configuration_revision,
            "dependency_hashes": dependency_hashes,
            "fixture_seeds": fixture_seeds, "mutants": mutants, "executed": executed,
            "failpoint_fired": failpoint_fired}


def _observed(protection):
    """The observed protection state of a `upms status` protection object, or None when none was observed."""
    if protection is None:
        return None
    row, synchronized = protection["would_lose"]["row"], protection["replica_synchronized"]
    if row not in _ROWS or type(synchronized) is not bool or synchronized != (row == "replica"):
        raise ValueError("inconsistent protection state")
    return {"would_lose_row": row, "replica_synchronized": synchronized}


def _node_loss(row, result):
    """(node-loss claim, its generated statement) for an observed row and the case's final result."""
    if row is None:
        return "not_observed", "Node-loss durability is not claimed: no `upms status` protection state was observed."
    if row != "replica":
        return "unclaimed", (f"Node-loss durability is not claimed: `upms status` reports the would-lose row "
                             f"{row}, with no synchronized data replica.")
    if result != "pass":
        return "unclaimed", (f"Node-loss durability is not claimed: a synchronized data replica is bound, but the "
                             f"case's result is {result}.")
    return "claimed", "Node-loss durability is claimed: a synchronized data replica is bound and the case passed."


def protection_evidence(*, result, build_hashes, profile_revision, configuration_revision, fixture_seeds, mutants,
                        executed, failpoint_fired, protection=None, dependency_hashes=None, oracle=None,
                        limitations=None):
    """A W-28 protection record, its claim tuple generated from the observed protection object."""
    if not (oracle is None or isinstance(oracle, str)) or not (
            limitations is None or isinstance(limitations, list) and all(isinstance(x, str) for x in limitations)):
        raise ValueError("caller oracle and limitations are text")
    observed = _observed(protection)
    final = _final(result, mutants, executed, failpoint_fired)
    if observed is None:
        final = "gap"
        subject, claimed_property = "deployment protection, `upms status` protection state not observed", _UNOBSERVED
        generated_oracle = "None: no `upms status` protection object was observed, so the case is a gap"
        row = None
    else:
        row = observed["would_lose_row"]
        subject = f"deployment protection, `upms status` would-lose row {row}"
        claimed_property = _DURABLE if row == "replica" else _WITHOUT_REPLICA
        generated_oracle = (f"`upms status` protection object: would-lose row {row}, replica_synchronized "
                            f"{str(observed['replica_synchronized']).lower()}")
    node_loss, statement = _node_loss(row, final)
    return {"kind": "protection", "subject": subject, "property": claimed_property, "oracle": generated_oracle,
            "result": final, "observed_result": result,
            "limitations": [_CLAIM_SCOPE if node_loss == "claimed" else statement], "build_hashes": build_hashes,
            "profile_revision": profile_revision, "configuration_revision": configuration_revision,
            "dependency_hashes": dependency_hashes,
            "fixture_seeds": fixture_seeds, "mutants": mutants, "executed": executed,
            "failpoint_fired": failpoint_fired, "protection_observed": observed,
            "protection_row": row, "node_loss_durability": node_loss, "node_loss_statement": statement,
            "caller_input": {"attribution": _CALLER, "oracle": oracle, "limitations": limitations}}


def validate(record):
    """Rebuild a record from its inputs; refuse one whose claim its producer did not generate. Returns its kind."""
    shared = {key: record[key] for key in _SHARED}
    if record.get("kind") == "general":
        rebuilt = evidence(subject=record["subject"], property=record["property"], oracle=record["oracle"],
                           result=record["observed_result"], limitations=record["limitations"], **shared)
    elif record.get("kind") == "protection":
        observed, caller = record["protection_observed"], record["caller_input"]
        protection = observed and {"would_lose": {"row": observed["would_lose_row"]},
                                   "replica_synchronized": observed["replica_synchronized"]}
        rebuilt = protection_evidence(protection=protection, result=record["observed_result"],
                                      oracle=caller["oracle"], limitations=caller["limitations"], **shared)
    else:
        raise ValueError("unknown evidence record kind")
    if rebuilt != record:
        raise ValueError("evidence record does not match its observed inputs")
    return record["kind"]


def protection_claim(record):
    """W-28's reading of a record: (node-loss claim, would-lose row) of a valid protection record only."""
    if validate(record) != "protection":
        raise ValueError("a general record is not protection evidence")
    return record["node_loss_durability"], record["protection_row"]
