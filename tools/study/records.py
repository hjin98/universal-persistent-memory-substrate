"""Shared study file format and deterministic sampling."""
from __future__ import annotations

import hashlib
import json
import random
import re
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


# Evidence 1.79 W-28, D4 §24 R-10: node-loss durability needs a synchronized data replica. The
# record states it only from the observed `upms status` protection object; its prose cannot.
_NODE_LOSS = re.compile(r"node[\W_]*(?:loss|failure|outage)"
                        r"|los(?:e|s|ing)[\W_]+(?:of[\W_]+)?(?:the[\W_]+)?(?:primary[\W_]+)?node", re.I)


def _node_loss(protection):
    """(the status's would-lose row, the node-loss claim) of an observed protection object."""
    if protection is None:
        return None, "not_observed"
    row, synchronized = protection["would_lose"]["row"], protection["replica_synchronized"]
    if (row not in {"replica", "verified_off_machine", "declared_only", "none"} or type(synchronized) is not bool
            or synchronized != (row == "replica")):
        raise ValueError("inconsistent protection state")
    return row, "claimed" if synchronized else "unclaimed"


def evidence(*, subject, property, oracle, result, limitations, build_hashes,
             profile_revision, configuration_revision, fixture_seeds, mutants,
             executed, failpoint_fired, dependency_hashes=None, protection=None):
    if result not in {"pass", "fail", "gap"}:
        raise ValueError("invalid evidence result")
    protection_row, node_loss = _node_loss(protection)
    if node_loss != "claimed" and any(_NODE_LOSS.search(text) for text in (subject, property, oracle, *limitations)):
        raise ValueError("node-loss durability is stated only from an observed synchronized replica")
    gap = not executed or failpoint_fired is False or not mutants or any(
        status != "killed" for status in mutants.values())
    return {"subject": subject, "property": property, "oracle": oracle,
            "result": "gap" if gap else result, "observed_result": result,
            "limitations": limitations, "build_hashes": build_hashes,
            "profile_revision": profile_revision, "configuration_revision": configuration_revision,
            "dependency_hashes": dependency_hashes,
            "fixture_seeds": fixture_seeds, "mutants": mutants, "executed": executed,
            "failpoint_fired": failpoint_fired,
            "protection_row": protection_row, "node_loss_durability": node_loss}
