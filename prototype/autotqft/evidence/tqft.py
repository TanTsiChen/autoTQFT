"""Public category-to-topological-qualification entry; original DBs stay read-only."""

from autotqft.evidence import category, category_properties as PROPERTIES, exact_json as JSON


def qualify(retained_root, *, properties=None, seconds=None, progress=None):
    """Read the original complete proof once, then qualify its mathematical data.

This returns a derived report, not a new category, scientific DB admission or
proof of lattice realization. Interpretation selection belongs to its consumer.
An optional original PropertyRecord can supply its already checked metric on
this exact presentation. Its selected twists are not selected by this operation.
"""
    from autotqft.verification.qualification import qualify as mathematics

    original = category.read(retained_root, include_construction=False)
    braided = original["proposition_profile"] == "braided-fusion-category-validity@v1"
    spec = JSON.loads_source_json(original["complete_spec_raw"])
    metric_check = None
    if properties is not None:
        received = PROPERTIES.inspect_record(properties,
            category_reference=original["result_reference"],
            presentation_reference=original["complete_presentation_reference"],
            spec=spec, braided=braided)
        metric = received["assessment"]["checks"].get("metric")
        if metric is not None and metric["outcome"] == "PROVED":
            metric_check = metric
    result = mathematics(spec, braided=braided, metric_check=metric_check,
                         seconds=seconds, progress=progress)
    result.update(retained_result_reference=original["result_reference"],
                  complete_presentation_reference=original["complete_presentation_reference"])
    if metric_check is not None:
        result["metric_property_reference"] = received["reference"]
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
