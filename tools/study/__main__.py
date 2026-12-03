"""Offline study file programs. Outputs containing items belong in oracle custody."""
from __future__ import annotations

import argparse
import hashlib
import importlib
import json
import os
import sys
from pathlib import Path

from . import analysis, isolation, kstar, plant, qualification, reports
from .records import VERSION, evidence, write


def _kstar(*, parts, budget, span_text, tokenizer_path, internal_floors, structure_floors, returned_context_floors,
           floor_provenance, bundle_inventory_complete, adapter):
    costs, identity = kstar.bound_span_costs(
        span_text, tokenizer_path=tokenizer_path, internal_floors=internal_floors,
        structure_floors=structure_floors, returned_context_floors=returned_context_floors,
    )
    parts = [kstar.Part(part["name"], tuple(map(frozenset, part["bundles"])),
                        kstar.Cost(**part["answer_cost_floor"])) for part in parts]
    return kstar.adjudicate(parts, costs, kstar.Budget(kstar.Cost(**budget["size"]), budget["engine_seconds"],
                                                      budget["task_context"]),
                            adapter, bundle_inventory_complete=bundle_inventory_complete,
                            floor_provenance=floor_provenance, tokenizer_identity=identity)


OPERATIONS = {
    "plant-audit": plant.audit_sheet, "plant-audit-result": plant.audit_result,
    "detect-leak": isolation.check_leaks,
    "kstar": _kstar, "kstar-inventory": kstar.inventory, "kstar-sample": kstar.second_sample,
    "kstar-disagreement": kstar.disagreement,
    "compare": analysis.comparative, "calibration": analysis.calibration,
    "calibration-rates": qualification.calibration_rates, "check-freeze": qualification.freeze,
    "declaration-sample": reports.declaration_sample, "declaration-report": reports.declaration_report,
    "judge-sample": reports.judge_sample, "judge-report": reports.judge_report,
    "retrieval-sample": reports.retrieval_sample, "retrieval-report": reports.retrieval_report,
    "coordination-sample": reports.coordination_sample, "coordination-report": reports.coordination_report,
    "context-report": reports.context_report,
    "evidence": evidence,
}


def _adapter(name):
    os.environ["ORT_DISABLE_TELEMETRY"] = "1"
    module, symbol = name.split(":", 1)
    return getattr(importlib.import_module(module), symbol)


def _generate(packet, public_dir, oracle_dir):
    # Fixed comparative population; supplementary bench/qualification sizes come from a plan.
    if packet["purpose"] == "comparative":
        sizes = {"development": 100, "held_out": 100, "category_minimum": 10, "bench": False}
    elif packet["purpose"] in {"bench", "supplementary"}:
        sizes = {key: packet[key] for key in ("development", "held_out", "category_minimum")}
        sizes["bench"] = packet["purpose"] == "bench"
    else:
        raise ValueError("invalid corpus purpose")
    pairs = plant.episodes(packet["seed"], **sizes)
    plant.write_stores(public_dir, oracle_dir, pairs, seed=packet["seed"],
                       configuration={**packet, **sizes})


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    generator = sub.add_parser("generate")
    generator.add_argument("input", type=Path)
    generator.add_argument("public", type=Path)
    generator.add_argument("oracle", type=Path)
    generator.add_argument("--input-manifest", type=Path, required=True)
    for name in (*OPERATIONS, "lineage-init", "lineage-enroll", "lineage-assess"):
        command = sub.add_parser(name)
        command.add_argument("input", type=Path)
        command.add_argument("output", type=Path)
        if name in {"kstar", "kstar-inventory", "retrieval-report"}:
            command.add_argument("--adapter", required=True,
                                 help="trusted local module:symbol for the product witness or reference matcher")
    args = parser.parse_args(argv)
    raw = args.input.read_bytes()
    run = args.input_manifest if args.action == "generate" else args.output
    if args.action == "generate":
        isolation.separate(args.public, run)
        isolation.separate(args.oracle, run)
    run.mkdir(mode=0o700)
    write(run / "manifest.json", {
        "operation": args.action, "version": VERSION, "input_sha256": hashlib.sha256(raw).hexdigest(),
        "python": sys.version.split()[0], "adapter": getattr(args, "adapter", None),
        "implementation": {file.name: hashlib.sha256(file.read_bytes()).hexdigest()
                           for file in sorted(Path(__file__).resolve().parent.glob("*.py"))},
    })
    try:
        # The private copy preserves rows, attempts, exclusions and all input choices for review.
        with (run / "input.json").open("xb") as stream:
            stream.write(raw)
        packet = json.loads(raw)
        if args.action == "generate":
            _generate(packet, args.public, args.oracle)
            result = {"completed": True, "generator": plant.GENERATOR}
        elif args.action == "lineage-init":
            lineage = qualification.Lineage(packet.pop("root"))
            lineage.initialize(**packet)
            result = {"initialized": True}
        elif args.action == "lineage-enroll":
            result = qualification.Lineage(packet["root"]).enroll(packet["plan"])
        elif args.action == "lineage-assess":
            result = qualification.Lineage(packet["root"]).assess(packet["number"], packet["rows"])
        else:
            if args.action == "kstar":
                packet["adapter"] = _adapter(args.adapter)
            if args.action == "kstar-inventory":
                packet["judge"] = _adapter(args.adapter)
            if args.action == "retrieval-report":
                packet["reference_matcher"] = _adapter(args.adapter)
            result = OPERATIONS[args.action](**packet)
        write(run / "result.json", result)
    except Exception as error:
        # A run manifest shows its failure. Do not print input fragments in a diagnostic.
        write(run / "failure.json", {"error_type": type(error).__name__})
        print("study command failed; consult the private run record", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
