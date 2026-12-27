"""Public category-to-topological-qualification entry; original DBs stay read-only."""

from autotqft.evidence import category, category_properties as PROPERTIES, exact_json as JSON


def _metric(original, spec, properties):
    if properties is None:
        return None, None, None
    received = PROPERTIES.inspect_record(properties,
        category_reference=original["result_reference"],
        presentation_reference=original["complete_presentation_reference"],
        spec=spec, braided=original["proposition_profile"] == "braided-fusion-category-validity@v1")
    assessment = received["assessment"]
    if "gram" not in assessment["witnesses"]:
        return None, None, None
    metric = assessment["checks"].get("metric", {
        "outcome": "UNRESOLVED", "reason": "The supplied Gram check did not complete."})
    if metric["outcome"] == "PROVED":
        return metric, received["reference"], None
    # Only a positive check can be used as a mathematical premise.
    return None, None, {"reference": received["reference"], "outcome": metric["outcome"],
                        "reason": metric["reason"]}


def qualify(retained_root, *, properties=None, seconds=None, progress=None):
    """Read the original complete proof once, then qualify its mathematical data.

    The physical decision concerns the supplied braiding. The report also
    retains each mathematical interpretation at its original scope.
    An optional original PropertyRecord can supply its already checked metric
    on this exact presentation. Its selected twists remain independent.
    """
    from autotqft.verification.qualification import qualify as mathematics

    original = category.read(retained_root, include_construction=False)
    braided = original["proposition_profile"] == "braided-fusion-category-validity@v1"
    spec = JSON.loads_source_json(original["complete_spec_raw"])
    metric_check, metric_reference, rejected = _metric(original,spec,properties)
    result = mathematics(spec, braided=braided, metric_check=metric_check,
                         seconds=seconds, progress=progress)
    result.update(retained_result_reference=original["result_reference"],
                  complete_presentation_reference=original["complete_presentation_reference"])
    if metric_check is not None:
        result["metric_property_reference"] = metric_reference
    if rejected is not None:
        result["supplied_metric"] = rejected
    return result


def qualify_spin(retained_root, extension_root, *, fermion, embedding,
                 extension_properties=None, seconds=None, progress=None):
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
    metric_check,metric_reference,_ = _metric(originals[1],extension,extension_properties)
    result = mathematics.qualify_spin(extension,fermion=fermion,parent_labels=labels,
        metric_check=metric_check,seconds=seconds,progress=progress)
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
    parser.add_argument("--properties", type=Path, help="Optional original property record; reuses only its proved metric")
    parser.add_argument("--seconds", type=float, help="Optional operation allowance; expiry is not a scientific negative")
    args = parser.parse_args(argv)
    properties = (None if args.properties is None else PROPERTIES.PropertyRecord.load(
        FILES.read_regular(args.properties, "category properties")))
    result = qualify(args.category, properties=properties, seconds=args.seconds,
        progress=lambda event: print(json.dumps(event, ensure_ascii=True), file=sys.stderr, flush=True))
    print(json.dumps(result, ensure_ascii=True, allow_nan=False))
    return 0 if result["status"] == "evaluated" else 2


if __name__ == "__main__":
    raise SystemExit(main())
