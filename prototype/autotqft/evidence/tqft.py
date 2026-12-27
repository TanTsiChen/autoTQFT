"""Public category-to-topological-qualification entry; original DBs stay read-only."""

from autotqft.evidence import category, category_properties as PROPERTIES, exact_json as JSON


def selected_fermion(report):
    """Read the request even on failure. Older reports recorded only successful selections."""
    data = report.get("data")
    evaluated = data.get("fermion") if isinstance(data, dict) else None
    if "requested_fermion" not in report:
        return evaluated
    requested = report["requested_fermion"]
    if not isinstance(requested, str) or not requested or (data is not None and requested != evaluated):
        raise ValueError("The selected fermion must match the spin-refinement report.")
    return requested


def report_index(report):
    """Small navigation view of a derived report. Keep each subject and decision separate."""
    from autotqft.verification.qualification import check_spin_report, direct_selection, observable_index

    view = {key: report[key] for key in ("scope", "status", "reason") if key in report}
    if report["scope"] == "selected_spin_torus":
        data = report.get("data") or {}
        sectors = data.get("sectors")
        view["spin_torus"] = {
            "data_path": ["data"], "fields": sorted(data),
            "fermion": selected_fermion(report),
            "mapping_class_actions_complete": data.get("mapping_class_actions_complete"),
            "sector_dimensions": {key: sector["dimensions"] for key, sector in sectors.items()
                                  if isinstance(sector, dict) and "dimensions" in sector}
                                 if isinstance(sectors, dict) else {}}
        if report.get("status") == "evaluated" and data:
            check_spin_report(report, report["embedding"].values() if "embedding" in report else None)
            view["spin_torus"]["observables"] = observable_index(data, ["data"], basis="spin_sectors")
        for key in ("extension_unitarizable", "extension_modular_status", "extension_metric"):
            if key in report:
                view["spin_torus"][key] = report[key]
        if "extension_checks" in report:
            view["spin_torus"]["extension_checks_path"] = ["extension_checks"]
        return view
    view["direct"], selected = direct_selection(report)
    view["branches"] = {}
    for name, branch in report["interpretations"].items():
        data = branch.get("data") if isinstance(branch.get("data"), dict) else {}
        if name == view["direct"].get("branch"):
            data = selected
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


def _spin_fields(report, matrix, entropy_prediction, scalar):
    """Render maps between named spin sectors. Keep even and odd proofs independent."""
    from copy import deepcopy
    from autotqft.verification.qualification import check_spin_report, ribbon_s_convention
    data = report["data"]
    check_spin_report(report, report["embedding"].values() if "embedding" in report else None)
    fermion = selected_fermion(report)

    def torus():
        return {**{k: data[k] for k in ("genus", "surface_assumptions", "spin_convention")},
                "sectors": {s: {k: deepcopy(row[k]) for k in ("spin_structure", "dimensions")}
                            for s, row in data["sectors"].items()}}

    def maps():
        result = deepcopy(data["maps"])
        for operations in result.values():
            for row in operations.values():
                for parity in ("even", "odd"):
                    block = row[parity]
                    block["matrix"] = matrix(block["matrix"]) if block["status"] == "PROVED" else None
        return result

    def bases():
        return {s: {"odd": deepcopy(row["odd_basis"]),
                    "even": [[{**term, "coefficient": scalar(term["coefficient"])} for term in vector]
                             for vector in row["even_basis"]]} for s, row in data["sectors"].items()}

    return {
        "type": lambda: "fermionic_spin_torus", "basis": lambda: "spin_sectors",
        "fermion": lambda: fermion, "torus_ground_space": torus,
        "sector_bases": bases, "maps": maps,
        "mapping_class_actions_complete": lambda: data["mapping_class_actions_complete"],
        "sector_basis_convention": lambda: data["sector_basis_convention"],
        "S_convention": lambda: ("Even blocks restrict the extension S. " + ribbon_s_convention("simple_objects")
                                 + " Odd R-R uses the fermion-punctured S in the stated basis."),
        "T_convention": lambda: data["T_convention"],
        "topological_entanglement_entropy": entropy_prediction,
    }


def numerical_predictions(report, *, field=None):
    """Render the physical predictions of interpret(), qualify() or qualify_spin().

    The caller owns the original report. Rendering neither authenticates arbitrary
    input nor replaces the exact report in a lattice task.
    Selecting one top-level field limits conversion and availability to that field.
    """
    import math
    from copy import deepcopy
    from functools import cache
    from sympy import log
    from autotqft.backends import exact_algebraic
    from autotqft.verification.tqft import GENERAL_PROFILE, direct_observables
    from autotqft.verification.qualification import check_direct_predictions

    view = {"view": "numerical", "floating_point_certified": False}
    spin = report.get("scope") == "selected_spin_torus"
    if spin:
        if report.get("status") != "evaluated":
            return {**view, "status": "unresolved", "fermion": selected_fermion(report),
                    "reason": report.get("reason") or "Spin refinement did not complete."}
        data = report["data"]
    else:
        direct = report if report.get("profile") == GENERAL_PROFILE else direct_observables(
            report, include_twist_matrix=field in (None, "topological_T", "topological_T_squared"))
        if direct["status"] != "interpreted":
            return {**view, **{k: direct[k] for k in ("status", "reason", "mathematical_assessment") if k in direct}}
        if direct is report:
            try:
                direct = {**direct, "derived_data": check_direct_predictions(direct)}
            except ValueError as error:
                return {**view, "status": "unavailable", "reason": str(error)}
        scope, data = direct["physical_scope"], direct["derived_data"]
    decode = exact_algebraic.LiteralDecoder()

    @cache
    def number(value):
        z = complex(value)
        if not (math.isfinite(z.real) and math.isfinite(z.imag)):
            raise ValueError("Non-finite numerical prediction.")
        return z

    def real(value):
        if value.is_real is not True:
            raise ValueError("A real prediction is required.")
        return number(value).real

    def matrix(rows):
        rows = [[number(decode(entry)) for entry in row] for row in rows]
        return {"real": [[z.real for z in row] for row in rows],
                "imaginary": [[z.imag for z in row] for row in rows]}

    def entropy_prediction():
        entropy = data["topological_entanglement_entropy"]
        gamma = entropy["gamma_nats"]
        argument = decode(gamma["argument"])
        if gamma["log_base"] != "e" or argument.is_positive is not True:
            raise ValueError("Missing positive argument for the vacuum-disk entropy.")
        return {**entropy, "gamma_nats": real(log(argument))}

    def scalar(value):
        z = number(decode(value))
        return {"real": z.real, "imaginary": z.imag}

    def bulk_fields(scope):
        from autotqft.verification.qualification import modular_block, ribbon_s_convention
        fermionic = scope["basis"] == "fermion_orbits"
        block, _, twist_matrix = modular_block(data, scope["basis"])
        spins = "topological_spins_mod_half" if fermionic else "topological_spins_mod_1"
        fields = {
            "type": lambda: scope["type"],
            "basis": lambda: scope["basis"],
            "matrix_dimension": lambda: len(block["normalized_S"]),
            "vacuum_index": lambda: block["vacuum_index"],
            "normalized_S": lambda: matrix(block["normalized_S"]),
            twist_matrix: lambda: matrix(block[twist_matrix]),
            "quantum_dimensions": lambda: [real(decode(v)) for v in block["quantum_dimensions"]],
            "total_quantum_dimension": lambda: real(decode(block["total_quantum_dimension"])),
            "topological_entanglement_entropy": entropy_prediction,
        }
        fields["S_convention"] = lambda: ribbon_s_convention(scope["basis"])
        if fermionic:
            fields["T_squared_convention"] = lambda: scope["T_squared"]
        if block.get(spins) is not None:
            fields[spins] = lambda: [real(decode(v)) if v is not None else None for v in block[spins]]
        if fermionic:
            fields.update(representatives=lambda: list(block["representatives"]),
                          fermion_pairs=lambda: deepcopy(data["fermion_pairs"]),
                          local_fermion=lambda: data["local_fermion"],
                          torus_ground_space=lambda: deepcopy(data["torus_ground_space"]),
                          modular_spin_structure=lambda: "00", spin_TQFT=lambda: data["spin_TQFT"])
        else:
            fields.update(labels=lambda: list(data["labels"]), T_convention=lambda: data["T_convention"],
                          closed_surface_ground_space=lambda: deepcopy(data["closed_surface_ground_space"]))
        return fields

    try:
        fields = _spin_fields(report, matrix, entropy_prediction, scalar) if spin else bulk_fields(scope)
        charge = ("chiral_central_charge_mod_half" if not spin and scope["basis"] == "fermion_orbits"
                  else "chiral_central_charge_mod_8")
        if data.get(charge) is not None:
            fields[charge] = lambda: real(decode(data[charge]))
        if field is not None and (not isinstance(field, str) or
                                  field not in view and field != "status" and field not in fields):
            return {**view, "status": "unavailable",
                    "reason": "The requested field is absent from these numerical predictions."}
        return {**view, "status": "available",
                **{name: render() for name, render in fields.items() if field is None or field == name}}
    except (ArithmeticError, KeyError, TypeError, ValueError,
            exact_algebraic.ProductExactAlgebraicOperationalUnavailable):
        return {**view, "status": "unavailable",
                "reason": "Numerical conversion failed. Consult the exact qualification report."}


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


def read_qualification_input(root):
    """Return a checked proof and its parsed spec for use within the current request."""
    original = category.read(root, include_construction=False)
    return original, JSON.loads_source_json(original["complete_spec_raw"])


def interpret(retained_root, *, properties=None, gram=None, seconds=None, progress=None):
    """Identify the bulk anyon theory of the given N/F/R and derive its testable predictions.

    A physical interpretation requires a proved unitary modular or
    super-modular branch. Other decisions leave derived_data empty.
    """
    return qualify_checked(read_qualification_input(retained_root), properties=properties, gram=gram,
                           seconds=seconds, progress=progress, direct=True)


def qualify(retained_root, *, properties=None, gram=None, seconds=None, progress=None):
    """Read the original complete proof once, then qualify its mathematical data.

This returns a derived report, not a new category, scientific DB admission or
proof of lattice realization. Interpretation selection belongs to its consumer.
An optional original PropertyRecord can supply its already checked metric on
this exact presentation. Its selected twists are not selected by this operation.
"""
    return qualify_checked(read_qualification_input(retained_root), properties=properties, gram=gram,
                           seconds=seconds, progress=progress)


def qualify_checked(checked, *, properties=None, gram=None, seconds=None, progress=None, direct=False):
    """Use the proof and presentation from one owner-checked read in this request."""
    from autotqft.verification.qualification import qualify as mathematics

    original, spec = checked
    braided = original["proposition_profile"] == "braided-fusion-category-validity@v1"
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
    return qualify_spin_checked(
        read_qualification_input(retained_root), read_qualification_input(extension_root),
        fermion=fermion, embedding=embedding, extension_properties=extension_properties,
        extension_gram=extension_gram, seconds=seconds, progress=progress)


def qualify_spin_checked(checked_parent, checked_extension, *, fermion, embedding,
                         extension_properties=None, extension_gram=None, seconds=None, progress=None):
    """Use both proof/spec pairs from the current request's checked reads."""
    from autotqft.verification import qualification as mathematics

    original, parent = checked_parent
    other, extension = checked_extension
    if any(record["proposition_profile"] != "braided-fusion-category-validity@v1" for record in (original, other)):
        raise ValueError("spin refinement requires original complete N/F/R proofs for both inputs")
    # Detach the selected map before using it for mathematics and reporting.
    embedding = dict(embedding) if type(embedding) is dict else embedding
    labels = mathematics.check_spin_embedding(parent,extension,embedding)
    metric_check,metric_reference = _metric(other,extension,extension_properties)
    result = mathematics.qualify_spin(extension,fermion=fermion,parent_labels=labels,
        metric_check=metric_check,gram=extension_gram,seconds=seconds,progress=progress)
    result.update(retained_result_reference=original["result_reference"],
        complete_presentation_reference=original["complete_presentation_reference"],
        extension_result_reference=other["result_reference"],
        extension_presentation_reference=other["complete_presentation_reference"],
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
    parser.add_argument("--numerical", action="store_true",
                        help="Show physical predictions in double precision for inspection.")
    parser.add_argument("--spin-extension", type=Path, help="Retained modular extension of this parent")
    parser.add_argument("--spin-selection", type=Path, help="JSON containing fermion and embedding in the extension")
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
    def progress(event):
        print(json.dumps(event, ensure_ascii=True), file=sys.stderr, flush=True)

    if args.spin_extension is not None or args.spin_selection is not None:
        if args.direct or args.spin_extension is None or args.spin_selection is None:
            parser.error("Use --spin-extension and --spin-selection together, without --direct.")
        selection = JSON.loads_source_json(FILES.read_regular(args.spin_selection, "spin selection"))
        if not isinstance(selection, dict) or set(selection) != {"fermion", "embedding"}:
            parser.error("Spin selection requires exactly fermion and embedding.")
        result = qualify_spin(args.category, args.spin_extension, **selection,
                              extension_properties=properties, extension_gram=gram,
                              seconds=args.seconds, progress=progress)
    else:
        operation = interpret if args.direct or args.numerical else qualify
        result = operation(args.category, properties=properties, gram=gram, seconds=args.seconds, progress=progress)
    if args.numerical:
        keys = ("retained_result_reference", "complete_presentation_reference", "extension_result_reference",
                "extension_presentation_reference", "requested_fermion", "embedding")
        result = {**numerical_predictions(result), **{key: result[key] for key in keys if key in result}}
    print(json.dumps(result, ensure_ascii=True, allow_nan=False))
    return 0 if result["status"] in ("evaluated", "interpreted", "available", "inapplicable") else 2


if __name__ == "__main__":
    raise SystemExit(main())
