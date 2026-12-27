"""Connect actual category-program outcomes to a prepared lattice-proposal task.

Whole-run inspection and explicit occurrence selection share the same original
proof/source checks. Selecting one category does not require unrelated results
or current host registration. No search, verification,
Hamiltonian construction or numerical calculation is implemented here.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path, PurePosixPath

from autotqft.evidence.exact_json import canonical_bytes
from autotqft.evidence import reference as REFERENCE
from autotqft.identity import complete_scalar as IDENTITY
from autotqft.realization.category_input import export_category_input
from autotqft.realization.lattice_task import add_tqft_arguments, binding, json_text, prepare_lattice_task
from autotqft.realization.tqft_interpretation import InterpretationUnavailable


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


def _complete_product(root, row, candidates):
    """Join a run occurrence to its independent proof and optional identity."""
    from autotqft.search.programs.validate import read_validation_input, read_validation_proof

    relative = "verification/%04d" % row["ordinal"]
    inspected = read_validation_proof(root, row)
    for candidate in candidates:
        read_validation_input(candidate, row, root, inspected)
    reference, identity = inspected["result_reference"], None
    evidence = row.get("identity_evidence")
    if evidence is not None:
        relative_identity = "identities/%04d.json" % row["ordinal"]
        if evidence.get("verification") != reference or evidence.get("path") != relative_identity:
            raise ValueError("Identity evidence does not bind this complete verification.")
        raw = _read(root, relative_identity)
        kernel = json.loads(raw)
        if evidence.get("kernel") != REFERENCE.build("identity-%d" % row["ordinal"], IDENTITY.KERNEL_SCHEMA, raw):
            raise ValueError("Identity evidence changed its recorded kernel.")
        IDENTITY.validate_complete_scalar_braided_identity_kernel(inspected["complete_spec_raw"], kernel)
        identity = {k: kernel["semantic_subject"][k] for k in ("id", "domain")}
    return relative, reference, identity


def _validation(root, row, candidates, ordinal, *, prior_identities=None):
    """Check one original occurrence; cross-occurrence comparison is explicit."""
    if (not isinstance(row, dict) or type(row.get("ordinal")) is not int or
            row["ordinal"] != ordinal or ordinal < 1 or not isinstance(row.get("outcome"), str) or
            row["outcome"] not in {
                POSITIVE, "verifier_positive", "verifier_rejection", "unresolved", "unsupported"}):
        raise ValueError("Category validation ordinals must preserve the recorded sequence.")
    view = {k: row[k] for k in (
        "ordinal", "candidate_record_id", "stage", "outcome", "reason", "identification",
        "verification_proved", "seconds", "cpu_seconds", "verifier_cpu_seconds") if k in row}
    matches = [c for c in candidates if isinstance(c, dict) and
               c.get("candidate_record_id") == row.get("candidate_record_id")]
    if not matches or not row.get("candidate_record_id"):
        raise ValueError("A validation must join a recorded category proposal.")
    view["identity_comparison"] = {
        "status": "not_computed", "prior_validation_ordinals": [], "novelty_assessed": False}
    if row.get("outcome") in {POSITIVE, "verifier_positive"} or row.get("retained_root") is not None:
        identified = row["outcome"] == POSITIVE
        if row.get("retained_root") == "verification/%04d" % ordinal:
            relative, reference, identity = _complete_product(root, row, matches)
        else:
            relative = "validations/%04d" % ordinal
            if row.get("retained_root") != relative:
                raise ValueError("A complete positive validation must bind its retained construction and proof.")
            _read(root, relative + "/RESULT.json")
            exported = export_category_input(root / relative)
            result = exported["retained_result"]
            reference = exported["retained_result_reference"]
            original_identity = result["body"]["braided_category_identity"]
            identity = {k: original_identity[k] for k in ("id", "domain")} if original_identity else None
            source_raw = canonical_bytes(exported["source_candidate"])
            if (row.get("retained_root_reference") != result["result_id"] or
                    row["candidate_record_id"] != exported["source_candidate"]["candidate_record_id"] or
                    any(_read(root, c.get("artifact")) != source_raw for c in matches)):
                raise ValueError("Category proposal, validation and retained evidence do not match.")
            if row.get("verification_receipt_id") != result["body"]["artifacts"]["verification_receipt"]["artifact_id"]:
                raise ValueError("The recorded validation receipt differs from the retained complete proof.")
        if row.get("identity") != identity or bool(identity) != identified or row.get("verification_proved") is not True:
            raise ValueError("Category proposal, validation and retained evidence do not match.")
        previous = [i for i, value in (prior_identities or ()) if value == identity] if identified else []
        if identified and prior_identities is not None:
            prior_identities.append((ordinal, identity))
        view.update({
            "retained_root": relative,
            "retained_result_reference": reference,
            "complete_category_input_ready": True,
            "identity": identity,
            "identity_comparison": {
                "scope": "earlier successful validations in this run and identity domain" if prior_identities is not None else "selected occurrence only; no run-wide comparison",
                "status": (("duplicate" if previous else "first_observed") if prior_identities is not None else "not_compared") if identified else "not_computed",
                "prior_validation_ordinals": previous, "novelty_assessed": False,
            },
        })
    return view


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
            not ledger["program"].strip() or
            any(not isinstance(ledger.get(k), list) for k in ("candidates", "validations", "errors"))):
        raise ValueError("Expected an existing category-program worker ledger.")
    candidates = ledger["candidates"]
    if any(not isinstance(c, dict) for c in candidates + ledger["errors"]):
        raise ValueError("Malformed category proposal accounting.")
    fields = ("ordinal", "program", "matrix_code", "candidate_record_id", "artifact",
              "outcome", "ruleset", "producer_kind", "method", "version", "experiment",
              "reuse_of", "method_origin", "categorical_profile")
    proposal_views = [{k: row[k] for k in fields if k in row} for row in candidates]
    outcomes = []
    prior_identities = []
    for ordinal, row in enumerate(ledger["validations"], 1):
        outcomes.append(_validation(root, row, candidates, ordinal, prior_identities=prior_identities))
    accounting = None
    if (root / "autotqft-dsh-run.json").exists():
        from autotqft.search import programs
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

    A supplied physical hypothesis file has no associated category certificate. A retained archive
    does not invent search accounting, global novelty or physical validity.
    A validation without a bound complete positive proof returns no target root.
    """
    if category_root is not None:
        if category_run is not None or validation is not None:
            raise ValueError("Select a retained category or a worker validation, not both.")
        root = Path(category_root).resolve(strict=True)
        if root.is_file():
            from autotqft.realization.lattice_task import supplied_target
            raw = root.read_bytes()
            target = supplied_target(raw)
            return {"source_scope": "supplied_hypothesis", "target": target["target"],
                    "source": target["source"], "binding": binding(raw)}, root
        category = export_category_input(root)
        identity = category["retained_result"].get("body", {}).get("braided_category_identity")
        return {"source_scope": "explicit_retained_category",
                "retained_result_reference": category["retained_result_reference"],
                "identity": {k: identity[k] for k in ("id", "domain")} if identity else None,
                "limits": ["No category-worker outcomes or novelty assessment are supplied.",
                           "Complete category validity does not establish physical interpretation or realization."]}, root
    if category_run is None:
        raise ValueError("Supply a retained category or an explicit category-worker validation.")
    root = Path(category_run).resolve(strict=True)
    raw = _read(root, "worker/ledger.json")
    ledger = json.loads(raw)
    if (not isinstance(ledger, dict) or not isinstance(ledger.get("validations"), list) or
            not isinstance(ledger.get("candidates"), list) or type(validation) is not int or
            not 1 <= validation <= len(ledger["validations"])):
        raise ValueError("Select a recorded category validation explicitly.")
    selected = _validation(root, ledger["validations"][validation - 1],
                           ledger["candidates"], validation)
    if _read(root, "worker/ledger.json") != raw:
        raise ValueError("The category ledger changed during selection; read a fresh snapshot.")
    category = {"source_scope": "selected_category_validation",
                "worker_ledger_binding": binding(raw), "validation": selected,
                "limits": ["Only the selected occurrence and its original proof/source joins were checked.",
                           "No run-wide outcome, identity comparison or host-accounting qualification."]}
    relative = selected.get("retained_root") if selected.get("complete_category_input_ready") else None
    return category, root / relative if relative else None


def prepare_category_run_task(output, *, run_root, validation, brief, profile=None,
                              resources=(), interpretation=None, allow_uninterpreted=False,
                              interpretation_witness=None, interpretation_seconds=None,
                              qualify=False, qualification_seconds=None, tqft_reports=(),
                              spin_extension_root=None, spin_selection=None, spin_extension_properties=None,
                              spin_seconds=None):
    """Prepare one category with explicitly requested interpretation/qualification.

    Omission preserves complete category input without assigning a physical
    scope. Other outcomes remain in the original run.
    """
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
            interpretation_profile=profile,
            interpretation=interpretation, allow_uninterpreted=allow_uninterpreted,
            interpretation_witness=interpretation_witness, interpretation_seconds=interpretation_seconds,
            qualify=qualify, qualification_seconds=qualification_seconds,
            tqft_reports=tqft_reports, spin_extension_root=spin_extension_root, spin_selection=spin_selection,
            spin_extension_properties=spin_extension_properties, spin_seconds=spin_seconds,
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
    prepare.add_argument("--profile", help="Explicit mathematical interpretation scope; omitted means no interpretation.")
    add_tqft_arguments(prepare)
    prepare.add_argument("--interpretation", help="Research note; use --qualify or --tqft-report for computed predictions.")
    prepare.add_argument("--interpretation-witness", help="Presentation-bound exact Gram blocks. The supplied matrix profile also requires twists.")
    prepare.add_argument("--interpretation-seconds", type=float, help="Explicit native interpretation wall time.")
    prepare.add_argument("--allow-uninterpreted", action="store_true")
    args = parser.parse_args(argv)
    try:
        if args.command == "inspect":
            result = inspect_category_run(args.run_root)
        else:
            result = prepare_category_run_task(args.output, run_root=args.run_root,
                                               validation=args.validation, brief=args.brief,
                                               profile=args.profile, interpretation=args.interpretation,
                                               interpretation_witness=args.interpretation_witness,
                                               interpretation_seconds=args.interpretation_seconds,
                                               allow_uninterpreted=args.allow_uninterpreted,
                                               qualify=args.qualify, qualification_seconds=args.qualification_seconds,
                                               tqft_reports=args.tqft_reports, spin_extension_root=args.spin_extension_root,
                                               spin_selection=args.spin_selection, spin_seconds=args.spin_seconds,
                                               spin_extension_properties=args.spin_extension_properties)
    except (OSError, ValueError) as exc:
        parser.exit(2, str(exc) + "\n")
    print(json_text(result), end="")
    return 0 if args.command == "inspect" or result["task_created"] else 3


if __name__ == "__main__":
    raise SystemExit(main())
