"""Shared study file format and deterministic sampling."""
from __future__ import annotations

import hashlib
import json
import random
from pathlib import Path

VERSION = "study/4"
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
    # A run directory is exclusive. Neither a completed run nor a failed run is overwritten.
    with Path(path).open("xb") as stream:
        stream.write(canonical(value) + b"\n")


def read(path):
    return json.loads(Path(path).read_bytes())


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


# Evidence 1.79 W-28, D4 §24 R-10: node-loss durability needs a synchronized data replica. A record bound to an
# observed `upms status` protection object does not take the claim-bearing subject and property from its caller:
# it generates them, its node-loss claim and that claim's statement from the observed row and the case's result.
_ROWS = {"replica", "verified_off_machine", "declared_only", "none"}
_DURABLE = "No acknowledged commit is lost when the primary node is lost (D4 §24 R-10)"
_WITHOUT_REPLICA = "Without a synchronized data replica, node-loss durability is not claimed (D4 §24 R-10)"


def _protection_row(protection):
    """The `would_lose` row of an observed protection object, or None when none was observed."""
    if protection is None:
        return None
    row, synchronized = protection["would_lose"]["row"], protection["replica_synchronized"]
    if row not in _ROWS or type(synchronized) is not bool or synchronized != (row == "replica"):
        raise ValueError("inconsistent protection state")
    return row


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


def evidence(*, oracle, result, limitations, build_hashes, profile_revision, configuration_revision,
             fixture_seeds, mutants, executed, failpoint_fired, subject=None, property=None,
             dependency_hashes=None, protection=None):
    if result not in {"pass", "fail", "gap"}:
        raise ValueError("invalid evidence result")
    row = _protection_row(protection)
    if row is not None:
        if subject is not None or property is not None:
            raise ValueError("a protection record's subject and property are generated from the observed state")
        subject, property = (f"deployment protection, `upms status` would-lose row {row}",
                             _DURABLE if row == "replica" else _WITHOUT_REPLICA)
    elif not (isinstance(subject, str) and subject and isinstance(property, str) and property):
        raise ValueError("a record without an observed protection state names its subject and property")
    gap = not executed or failpoint_fired is False or not mutants or any(
        status != "killed" for status in mutants.values())
    final = "gap" if gap else result
    node_loss, statement = _node_loss(row, final)
    return {"subject": subject, "property": property, "oracle": oracle,
            "result": final, "observed_result": result,
            "limitations": limitations, "build_hashes": build_hashes,
            "profile_revision": profile_revision, "configuration_revision": configuration_revision,
            "dependency_hashes": dependency_hashes,
            "fixture_seeds": fixture_seeds, "mutants": mutants, "executed": executed,
            "failpoint_fired": failpoint_fired,
            "protection_row": row, "node_loss_durability": node_loss, "node_loss_statement": statement}
