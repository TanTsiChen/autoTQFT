"""Public category-to-topological-qualification entry; original DBs stay read-only."""

from autotqft.evidence import category, category_properties as PROPERTIES, exact_json as JSON


def report_index(report):
    """Small navigation view of a derived report. Keep each subject and decision separate."""
    from autotqft.verification.qualification import direct_interpretation, observable_index

    view = {key: report[key] for key in ("scope", "status", "reason") if key in report}
    if report["scope"] == "selected_spin_torus":
        data = report.get("data") or {}
        sectors = data.get("sectors")
        view["spin_torus"] = {
            "data_path": ["data"], "fields": sorted(data),
            "fermion": data.get("fermion"),
            "mapping_class_actions_complete": data.get("mapping_class_actions_complete"),
            "sector_dimensions": {key: sector["dimensions"] for key, sector in sectors.items()
                                  if isinstance(sector, dict) and "dimensions" in sector}
                                 if isinstance(sectors, dict) else {}}
        if report.get("status") == "evaluated" and data:
            view["spin_torus"]["observables"] = observable_index(data, ["data"], basis="spin_sectors")
        return view
    view["direct"] = direct_interpretation(report)
    view["branches"] = {}
    for name, branch in report["interpretations"].items():
        data = branch.get("data") if isinstance(branch.get("data"), dict) else {}
        row = {key: branch[key] for key in ("subject", "status", "unitary", "reason") if key in branch}
        row.update(data_path=["interpretations", name, "data"], fields=sorted(data))
        if name == "bosonic_modular" and isinstance(data.get("fermion_centralizers"), list):
            row["fermion_candidates"] = [item["fermion"] for item in data["fermion_centralizers"]
                                          if isinstance(item, dict) and "fermion" in item]
        if name == "fermionic_anyon" and data:
            row.update(local_fermion=data.get("local_fermion"), spin_TQFT=data.get("spin_TQFT"),
                       reduced_fields=sorted(data["reduced"]) if isinstance(data.get("reduced"), dict) else [])
        view["branches"][name] = row
    return view


def _metric(original, spec, properties):
    if properties is None:
        return None, None
    received = PROPERTIES.inspect_record(properties,
        category_reference=original["result_reference"],
        presentation_reference=original["complete_presentation_reference"],
        spec=spec, braided=original["proposition_profile"] == "braided-fusion-category-validity@v1")
    metric = received["assessment"]["checks"].get("metric")
    if metric is not None and metric["outcome"] == "PROVED":
        return metric, received["reference"]
    return None, None


def interpret(retained_root, *, properties=None, gram=None, seconds=None, progress=None):
    """Identify the bulk anyon theory of the given N/F/R and derive its testable predictions.

    A physical interpretation requires a proved unitary modular or
    super-modular branch. Other decisions leave derived_data empty.
    """
    return _evaluate(retained_root, properties, gram, seconds, progress, direct=True)


def qualify(retained_root, *, properties=None, gram=None, seconds=None, progress=None):
    """Read the original complete proof once, then qualify its mathematical data.

This returns a derived report, not a new category, scientific DB admission or
proof of lattice realization. Interpretation selection belongs to its consumer.
An optional original PropertyRecord can supply its already checked metric on
this exact presentation. Its selected twists are not selected by this operation.
"""
    return _evaluate(retained_root, properties, gram, seconds, progress, direct=False)


def _evaluate(retained_root, properties, gram, seconds, progress, *, direct):
    from autotqft.verification.qualification import qualify as mathematics

    original = category.read(retained_root, include_construction=False)
    braided = original["proposition_profile"] == "braided-fusion-category-validity@v1"
    spec = JSON.loads_source_json(original["complete_spec_raw"])
    metric_check, metric_reference = _metric(original,spec,properties)
    if direct and not braided:
        from autotqft.verification.qualification import GENERAL_PROFILE
        result = {"profile": GENERAL_PROFILE, "status": "unsupported", "derived_data": None,
                  "reason": "Direct anyon data require a complete N/F/R presentation."}
    else:
        result = mathematics(spec, braided=braided, metric_check=metric_check, gram=gram,
                             seconds=seconds, progress=progress)
        if direct:
            from autotqft.verification.tqft import physical_predictions
            result = physical_predictions(spec, original["complete_presentation_reference"], result)
    result.update(retained_result_reference=original["result_reference"],
                  complete_presentation_reference=original["complete_presentation_reference"])
    if metric_check is not None:
        result["metric_property_reference"] = metric_reference
    return result


def qualify_spin(retained_root, extension_root, *, fermion, embedding,
                 extension_properties=None, extension_gram=None, seconds=None, progress=None):
    """Selected genus-one spin refinement with two original complete proofs.

    `embedding` maps every parent simple into the supplied extension in the same
    fusion bases. No name, partial data, current constructor or guessed gauge
    can authenticate this relation. The native operation then qualifies the
    unitary modular extension and checks that the image is the full centralizer.
    Odd RR S uses the complete extension associator in its supplied fusion
    bases. A failed punctured-map replay stays unresolved; states are not dropped.
    """
    from autotqft.verification import qualification as mathematics

    originals = [category.read(root,include_construction=False) for root in (retained_root,extension_root)]
    if any(record["proposition_profile"] != "braided-fusion-category-validity@v1" for record in originals):
        raise ValueError("spin refinement requires original complete N/F/R proofs for both inputs")
    parent,extension = [JSON.loads_source_json(record["complete_spec_raw"]) for record in originals]
    # Detach the selected map before using it for mathematics and reporting.
    embedding = dict(embedding) if type(embedding) is dict else embedding
    labels = mathematics.check_spin_embedding(parent,extension,embedding)
    metric_check,metric_reference = _metric(originals[1],extension,extension_properties)
    result = mathematics.qualify_spin(extension,fermion=fermion,parent_labels=labels,
        metric_check=metric_check,gram=extension_gram,seconds=seconds,progress=progress)
    result.update(retained_result_reference=originals[0]["result_reference"],
        complete_presentation_reference=originals[0]["complete_presentation_reference"],
        extension_result_reference=originals[1]["result_reference"],
        extension_presentation_reference=originals[1]["complete_presentation_reference"],
        embedding=embedding,embedding_convention="same complete fusion bases; no inferred gauge equivalence")
    if metric_reference is not None:
        result["extension_metric_property_reference"] = metric_reference
    return result


def main(argv=None):
    import argparse
    import json
    from pathlib import Path
    import sys
    from autotqft.evidence import files as FILES

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("category", help="Original complete retained NF/NFR")
    parser.add_argument("--direct", action="store_true",
                        help="Identify the given bulk anyon theory and return its physical predictions.")
    metric = parser.add_mutually_exclusive_group()
    metric.add_argument("--properties", type=Path, help="Optional original property record; reuses only its proved metric")
    metric.add_argument("--gram", type=Path, help="Exact fusion-space Gram blocks, keyed by a|b|c")
    parser.add_argument("--seconds", type=float, help="Optional operation allowance; expiry is not a scientific negative")
    args = parser.parse_args(argv)
    properties = (None if args.properties is None else PROPERTIES.PropertyRecord.load(
        FILES.read_regular(args.properties, "category properties")))
    gram = None if args.gram is None else JSON.loads_source_json(FILES.read_regular(args.gram, "Gram blocks"))
    if args.gram is not None and not isinstance(gram, dict):
        parser.error("--gram requires an object keyed by a|b|c")
    operation = interpret if args.direct else qualify
    result = operation(args.category, properties=properties, gram=gram, seconds=args.seconds,
        progress=lambda event: print(json.dumps(event, ensure_ascii=True), file=sys.stderr, flush=True))
    print(json.dumps(result, ensure_ascii=True, allow_nan=False))
    return 0 if result["status"] in ("evaluated", "interpreted", "inapplicable") else 2


if __name__ == "__main__":
    raise SystemExit(main())
