"""Offline study file programs. Outputs containing items belong in oracle custody."""
from __future__ import annotations

import argparse
import hashlib
import importlib
import os
import sys
from pathlib import Path

from . import analysis, diagnostics, isolation, kstar, plant, qualification, reports
from .records import VERSION, digest, evidence, parse_packet, protection_evidence, read, write, write_bytes


def _kstar(*, parts, budget, span_text, tokenizer_path, internal_floors, structure_floors, returned_context_floors,
           floor_provenance, bundle_inventory_complete, adapter, attempt_sink, certified_context=None):
    costs, identity = kstar.bound_span_costs(
        span_text, tokenizer_path=tokenizer_path, internal_floors=internal_floors,
        structure_floors=structure_floors, returned_context_floors=returned_context_floors,
    )
    parts = [kstar.Part(part["name"], tuple(map(frozenset, part["bundles"])),
                        kstar.Cost(**part["answer_cost_floor"])) for part in parts]
    floor = (kstar.ContextFloor(span_text, tokenizer_path=tokenizer_path, **certified_context)
             if certified_context is not None else None)
    return kstar.adjudicate(parts, costs, kstar.Budget(kstar.Cost(**budget["size"]), budget["engine_seconds"],
                                                      budget["task_context"]),
                            adapter, bundle_inventory_complete=bundle_inventory_complete,
                            floor_provenance=floor_provenance, tokenizer_identity=identity,
                            context_floor=floor, attempt_sink=attempt_sink)


OPERATIONS = {
    "plant-audit": plant.audit_sheet, "plant-audit-result": plant.audit_result,
    "detect-leak": isolation.check_leaks,
    "kstar": _kstar, "kstar-inventory": kstar.inventory, "kstar-sample": kstar.second_sample,
    "kstar-disagreement": kstar.disagreement,
    "compare": analysis.comparative, "calibration": analysis.calibration,
    "shortcut-check": diagnostics.shortcut_check, "validate-condition": analysis.validate_condition,
    "study-planning": analysis.planning,
    "paired-lineage-init": qualification.initialize_paired_lineage,
    "register-bench": qualification.register_bench, "submit-bench": qualification.submit_bench,
    "compare-bench": analysis.bench_comparative,
    "prepare-comparison": qualification.prepare_comparison,
    "register-comparison": qualification.register_comparison,
    "submit-comparison": qualification.submit_comparison,
    "calibration-rates": qualification.calibration_rates, "check-freeze": qualification.freeze,
    "declaration-sample": reports.declaration_sample, "declaration-report": reports.declaration_report,
    "judge-sample": reports.judge_sample, "judge-report": reports.judge_report,
    "retrieval-sample": reports.retrieval_sample, "retrieval-report": reports.retrieval_report,
    "coordination-sample": reports.coordination_sample, "coordination-report": reports.coordination_report,
    "context-report": reports.context_report,
    "evidence": evidence, "protection-evidence": protection_evidence,
}


def _adapter(name):
    os.environ["ORT_DISABLE_TELEMETRY"] = "1"
    module, symbol = name.split(":", 1)
    return getattr(importlib.import_module(module), symbol)


def _generate(packet, public_dir, oracle_dir, questions_dir):
    purpose = packet["purpose"]
    if purpose == "comparative":
        held_out = packet.get("held_out", 0)
        if type(held_out) is not int or held_out not in (0, 200):
            raise ValueError("comparative generation draws exactly 200 held-out episodes when requested")
        development = packet.get("development", 0 if held_out else 100)
        if type(development) is not int or development not in (0, 100) or not (development or held_out):
            raise ValueError("invalid comparative development cohort size")
        sizes = {"development": development, "held_out": held_out, "category_minimum": 0, "bench": False}
    elif purpose in {"bench", "supplementary"}:
        sizes = {key: packet[key] for key in ("development", "held_out", "category_minimum")}
        sizes["bench"] = purpose == "bench"
    else:
        raise ValueError("invalid corpus purpose")
    sizes.update(context_budget=packet["context_budget"], tokenizer_path=packet["tokenizer_path"])
    configuration = {**packet, **sizes}
    if sizes["held_out"]:
        qualification.require_eligible_generators((plant.GENERATOR,))
    if purpose == "comparative" and sizes["held_out"]:
        plan = qualification.comparison_draw_plan(packet["paired_attempt"])
        if (plan["generator_seeds"]["held_out"] != packet["seed"]
                or plan["context_budget"]["reference_tokens"] != packet["context_budget"]
                or plan["reference_tokenizer_path"] != packet["tokenizer_path"]):
            raise ValueError("held-out generation must follow the prepared freeze")
        configuration["draw_plan_digest"] = digest(plan)
    pairs = plant.episodes(packet["seed"], purpose=purpose, **sizes)
    plant.write_stores(public_dir, oracle_dir, pairs, seed=packet["seed"],
                       configuration=configuration, questions_dir=questions_dir)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    generator = sub.add_parser("generate")
    generator.add_argument("input", type=Path)
    generator.add_argument("public", type=Path)
    generator.add_argument("oracle", type=Path)
    generator.add_argument("--questions", type=Path, required=True)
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
        isolation.separate(args.questions, run)
    decision_run = args.action in {"compare", "compare-bench"}
    pending = {"result_kind": "unclassified", "qualification_allowed": False} if decision_run else {}
    run.mkdir(mode=0o700)
    write(run / "manifest.json", {
        "operation": args.action, "version": VERSION, "input_sha256": hashlib.sha256(raw).hexdigest(),
        **pending,
        "python": sys.version.split()[0], "adapter": getattr(args, "adapter", None),
        "implementation": {str(file.relative_to(Path(__file__).resolve().parent)):
                           hashlib.sha256(file.read_bytes()).hexdigest()
                           for pattern in ("*.py", "phrases/*.txt")
                           for file in sorted(Path(__file__).resolve().parent.glob(pattern))},
    })
    try:
        # The generator manifest can be visible outside oracle custody.
        if args.action != "generate":
            write_bytes(run / "input.json", raw)
        packet = parse_packet(raw)
        if args.action == "generate":
            _generate(packet, args.public, args.oracle, args.questions)
            with (args.oracle / "input.json").open("xb") as stream:
                stream.write(raw)
            result = {"completed": True, "generator": read(args.oracle / "oracle.json")["version"]}
        elif args.action == "lineage-init":
            lineage = qualification.Lineage(packet.pop("root"))
            lineage.initialize(**packet)
            result = {"initialized": True}
        elif args.action == "lineage-enroll":
            result = qualification.Lineage(packet["root"]).enroll(packet["plan"])
        elif args.action == "lineage-assess":
            result = qualification.Lineage(packet.pop("root")).assess(**packet)
        else:
            if args.action == "kstar":
                packet["adapter"] = _adapter(args.adapter)
                journal = run / "attempts"
                journal.mkdir(mode=0o700)
                packet["attempt_sink"] = lambda number, stage, item: write(
                    journal / f"{number:08}.{stage}.json", item)
            if args.action == "shortcut-check":
                draws = run / "draws"
                draws.mkdir(mode=0o700)
                packet["draw_sink"] = lambda number, pairs: write(draws / f"{number:08}.json", pairs)
            if args.action == "kstar-inventory":
                packet["judge"] = _adapter(args.adapter)
            if args.action == "retrieval-report":
                packet["reference_matcher"] = _adapter(args.adapter)
            result = OPERATIONS[args.action](**packet)
        if args.action == "plant-audit":
            (run / "review.md").write_text(plant.audit_markdown(result))
        write(run / "result.json", result)
    except Exception as error:
        # A run manifest shows its failure. Do not print input fragments in a diagnostic.
        if isinstance(error, qualification.IneligibleGenerator):
            reason = {"reason": error.reason}
        elif isinstance(error, qualification.RefusedSubmission):
            reason = {"reason": str(error)}
        else:
            reason = {}
        write(run / "failure.json", {"error_type": type(error).__name__, **reason, **pending})
        print("study command failed; consult the private run record", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
