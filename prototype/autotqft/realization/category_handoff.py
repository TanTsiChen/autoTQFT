"""Connect actual category-program outcomes to a prepared lattice-proposal task.

This reads a snapshot of the existing worker ledger, reopens every recorded
positive through the public category reader and checks its source joins.
An explicit validation ordinal selects the target. No search, verification,
Hamiltonian construction or numerical calculation is implemented here.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path, PurePosixPath

from autotqft.evidence.exact_json import canonical_bytes
from autotqft.evidence.finite_symmetry import inspect_presented_proof
from autotqft.realization.category_input import export_category_input
from autotqft.realization.lattice_task import binding, json_text, prepare_lattice_task
from autotqft.realization.tqft_interpretation import PROFILE, InterpretationUnavailable
from autotqft.search import programs


POSITIVE = "verifier_positive_identity_terminal"


def _read(root, relative):
    if (not isinstance(relative, str) or "\\" in relative or
            PurePosixPath(relative).is_absolute() or
            PurePosixPath(relative).as_posix() != relative or
            any(p in {".", ".."} for p in PurePosixPath(relative).parts)):
        raise ValueError("Category-run references must be normalized relative paths.")
    path = root
    for part in PurePosixPath(relative).parts:
        path = path / part
        if path.is_symlink():
            raise ValueError("Category-run inputs must not follow symbolic links.")
    if not path.is_file():
        raise ValueError("A required category-run artifact is missing.")
    return path.read_bytes()


def inspect_category_run(run_root):
    """Return all recorded worker outcomes and evidence-checked positive joins.

    The ledger is operational provenance, not validity authority or a promise
    that a still-running producer has finished. A supplied DSH accounting
    manifest adds policy-denied requests; it does not replace evidence checks.
    """
    root = Path(run_root).resolve(strict=True)
    raw = _read(root, "worker/ledger.json")
    ledger = json.loads(raw)
    if (not isinstance(ledger, dict) or not isinstance(ledger.get("program"), str) or
            ledger["program"] not in programs.registry() or
            any(not isinstance(ledger.get(k), list) for k in ("candidates", "validations", "errors"))):
        raise ValueError("Expected an existing category-program worker ledger.")
    candidates = ledger["candidates"]
    if any(not isinstance(c, dict) for c in candidates + ledger["errors"]):
        raise ValueError("Malformed category proposal accounting.")
    fields = ("ordinal", "program", "matrix_code", "candidate_record_id", "artifact",
              "outcome", "ruleset", "producer_kind")
    proposal_views = [{k: row[k] for k in fields if k in row} for row in candidates]
    outcomes = []
    prior_identities = []
    for ordinal, row in enumerate(ledger["validations"], 1):
        if (not isinstance(row, dict) or type(row.get("ordinal")) is not int or
                row["ordinal"] != ordinal or not isinstance(row.get("outcome"), str) or
                row["outcome"] not in {
                    POSITIVE, "verifier_rejection", "unresolved", "unsupported"}):
            raise ValueError("Category validation ordinals must preserve the recorded sequence.")
        view = {k: row[k] for k in (
            "ordinal", "candidate_record_id", "stage", "outcome", "reason",
            "verification_proved", "seconds", "cpu_seconds", "verifier_cpu_seconds") if k in row}
        matches = [c for c in candidates if c.get("candidate_record_id") == row.get("candidate_record_id")]
        if not matches or not row.get("candidate_record_id"):
            raise ValueError("A validation must join a recorded category proposal.")
        if row.get("outcome") == POSITIVE:
            relative = "validations/%04d" % ordinal
            if (row.get("retained_root") != relative or row.get("stage") != "retention" or
                    row.get("verification_proved") is not True):
                raise ValueError("A positive validation must bind its retained terminal.")
            _read(root, relative + "/RESULT.json")
            exported = export_category_input(root / relative)
            result = exported["retained_result"]
            identity = {k: result["body"]["braided_category_identity"][k] for k in ("id", "domain")}
            source_raw = canonical_bytes(exported["source_candidate"])
            if (row.get("retained_root_reference") != result["result_id"] or
                    row.get("identity") != identity or
                    row["candidate_record_id"] != exported["source_candidate"]["candidate_record_id"] or
                    any(_read(root, c.get("artifact")) != source_raw for c in matches)):
                raise ValueError("Category proposal, validation and retained evidence do not match.")
            previous = [i for i, value in prior_identities if value == identity]
            prior_identities.append((ordinal, identity))
            view.update({
                "retained_root": relative,
                "retained_result_reference": exported["retained_result_reference"],
                "identity": identity,
                "identity_comparison": {
                    "scope": "earlier successful validations in this run and identity domain",
                    "status": "duplicate" if previous else "first_observed",
                    "prior_validation_ordinals": previous, "novelty_assessed": False,
                },
            })
        else:
            view["identity_comparison"] = {
                "status": "not_computed", "prior_validation_ordinals": [],
                "novelty_assessed": False,
            }
            if row.get("verification_proved") is True:
                relative = "verification/%04d" % ordinal
                if (row["outcome"] not in {"unsupported", "unresolved"} or
                        row.get("complete_verification_root") != relative or
                        row.get("verification_outcome") != "PROVED"):
                    raise ValueError("A saved complete proof must bind this validation attempt.")
                _read(root, relative + "/RECEIPT.json")
                for match in matches:
                    inspected = inspect_presented_proof(
                        root / relative, _read(root, match.get("artifact")), parameter_root=root / "candidates")
                    if inspected is None:
                        # Other constructors need their own recorded construction
                        # join. A positive ledger field alone cannot supply it.
                        break
                    if (inspected["source_candidate"]["candidate_record_id"] != row["candidate_record_id"] or
                            inspected["receipt_reference"]["artifact_id"] != row.get("verification_receipt_id")):
                        raise ValueError("The saved candidate/proof differs from this validation's receipt.")
                else:
                    view.update(complete_verification_root=relative,
                                retained_result_reference=inspected["receipt_reference"],
                                complete_category_input_ready=True)
        outcomes.append(view)
    accounting = None
    if (root / "autotqft-dsh-run.json").exists():
        manifest_raw = _read(root, "autotqft-dsh-run.json")
        manifest = json.loads(manifest_raw)
        if (programs.contract_errors(manifest, programs.RUN_SCHEMA) or
                manifest["body"]["program"]["name"] != ledger["program"]):
            raise ValueError("DSH accounting does not match the category program.")
        accounting = {
            "source_binding": binding(manifest_raw), "run_record_id": manifest["run_record_id"],
            "policy_denials": [r for r in manifest["body"]["validation_requests"]
                               if r["policy_decision"] == "deny"],
        }
    if _read(root, "worker/ledger.json") != raw:
        raise ValueError("The category ledger changed during inspection; read a fresh snapshot.")
    return {
        "source_scope": "snapshot_of_recorded_category_worker_outcomes",
        "program": ledger["program"], "worker_ledger_binding": binding(raw),
        "run_accounting": accounting, "proposals": proposal_views, "validations": outcomes,
        "errors": [{k: e[k] for k in ("method", "class", "reason") if k in e}
                   for e in ledger["errors"]],
        "positive_validation_ordinals": [r["ordinal"] for r in outcomes if r["outcome"] == POSITIVE],
        "complete_category_input_ordinals": [r["ordinal"] for r in outcomes
                                            if r["outcome"] == POSITIVE or r.get("complete_category_input_ready")],
        "limits": ["Retained evidence, not a worker status, establishes complete category validity.",
                   "Identity comparisons are scoped to this run, not global novelty.",
                   "Category validity does not supply a physical interpretation or lattice realization."],
    }


def select_category(*, category_run=None, validation=None, category_root=None):
    """Read an explicit retained target or one recorded worker validation.

    Both routes use the public complete-category reader. A retained archive
    does not invent search accounting, global novelty or physical validity.
    A validation without a bound complete positive proof returns no target root.
    """
    if category_root is not None:
        if category_run is not None or validation is not None:
            raise ValueError("Select a retained category or a worker validation, not both.")
        root = Path(category_root).resolve(strict=True)
        category = export_category_input(root)
        identity = category["retained_result"]["body"].get("braided_category_identity")
        return {"source_scope": "explicit_retained_category",
                "retained_result_reference": category["retained_result_reference"],
                "identity": {k: identity[k] for k in ("id", "domain")} if identity else None,
                "limits": ["No category-worker outcomes or novelty assessment are supplied.",
                           "Complete category validity does not establish physical interpretation or realization."]}, root
    if category_run is None:
        raise ValueError("Supply a retained category or an explicit category-worker validation.")
    category = inspect_category_run(category_run)
    if type(validation) is not int or not 1 <= validation <= len(category["validations"]):
        raise ValueError("Select a recorded category validation explicitly.")
    selected = category["validations"][validation - 1]
    relative = (selected.get("retained_root") if selected["outcome"] == POSITIVE else
                selected.get("complete_verification_root") if selected.get("complete_category_input_ready") else None)
    root = Path(category_run) / relative if relative else None
    return category, root


def prepare_category_run_task(output, *, run_root, validation, brief, profile=PROFILE,
                              resources=(), interpretation=None, allow_uninterpreted=False):
    """Prepare one explicitly selected target without discarding other outcomes."""
    root = Path(run_root).resolve(strict=True)
    if Path(output).resolve().is_relative_to(root):
        raise ValueError("The task output must be outside the source category run.")
    feedback, selected_root = select_category(category_run=root, validation=validation)
    summary = {"selected_validation": validation, "category_feedback": feedback,
               "task_created": False}
    if selected_root is None:
        return {**summary, "status": "category_not_ready", "interpretation": None}
    try:
        manifest = prepare_lattice_task(
            output, category_root=selected_root, brief=brief,
            interpretation_profile=profile if interpretation is None else None,
            interpretation=interpretation, allow_uninterpreted=allow_uninterpreted,
            resources=[("category-feedback.json", "reference", json_text(feedback).encode("utf-8")),
                       *resources])
    except InterpretationUnavailable as exc:
        return {**summary, "status": "interpretation_unavailable", "interpretation": exc.interpretation}
    return {**summary, "status": "proposal_input_ready", "task_created": True,
            "input_manifest": manifest}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    inspect = commands.add_parser("inspect", help="Inspect actual category-program feedback.")
    inspect.add_argument("run_root")
    prepare = commands.add_parser("prepare", help="Prepare a lattice task from one recorded validation.")
    prepare.add_argument("run_root")
    prepare.add_argument("--validation", required=True, type=int)
    prepare.add_argument("--brief", required=True)
    prepare.add_argument("--output", required=True)
    prepare.add_argument("--profile", default=PROFILE)
    prepare.add_argument("--interpretation", help="Supplied, independently scoped physical interpretation of this exact category.")
    prepare.add_argument("--allow-uninterpreted", action="store_true")
    args = parser.parse_args(argv)
    try:
        if args.command == "inspect":
            result = inspect_category_run(args.run_root)
        else:
            result = prepare_category_run_task(args.output, run_root=args.run_root,
                                               validation=args.validation, brief=args.brief,
                                               profile=args.profile, interpretation=args.interpretation,
                                               allow_uninterpreted=args.allow_uninterpreted)
    except (OSError, ValueError) as exc:
        parser.exit(2, str(exc) + "\n")
    print(json_text(result), end="")
    return 0 if args.command == "inspect" or result["task_created"] else 3


if __name__ == "__main__":
    raise SystemExit(main())
