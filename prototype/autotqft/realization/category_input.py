"""Export retained category data for proposal development through public readers.

The view is provisional consumer input, not a registered TQFT presentation,
an admission record or a standalone replacement for the retained evidence.
Only the finite-symmetry reader's complete scalar braided domain is supported.
"""

from __future__ import annotations

import argparse
from copy import deepcopy
import json
from pathlib import Path
import re

from autotqft.backends.algebraic_products import ExactProductRequiresNative
from autotqft.evidence.exact_json import canonical_bytes, loads_exact_json
from autotqft.evidence.finite_symmetry import (
    FiniteSymmetryVerifiedCategoryRejected,
    inspect_retained_result,
    read_retained_artifact,
    reopen,
)
from autotqft.identity.spine import fusion_grading, invertible_fusion_group
from autotqft.search.scalar_subcategory import braiding_transparency
from autotqft.verification.scalar_spec import (
    CompleteScalarSpecRejected,
    check_finite_abelian_fusion_labels,
)


def export_category_input(retained_root):
    """Reopen one immutable result and preserve its data, origin and claim scope.

    Reopening validates recorded proof and identity joins; this function does
    not rerun the category verifier or infer physical structures. Historical
    v2 still performs its original constructor replay. The optional group
    enrichment checks only N against explicitly supplied group coordinates. The
    original retained root remains necessary to reopen the complete evidence.
    No method, family name or selected target determines acceptance here.
    """
    summary = reopen(retained_root)
    inspected = inspect_retained_result(retained_root, summary)
    spec = loads_exact_json(inspected["complete_spec_raw"].decode("utf-8"))
    subject = inspected["complete_presentation_reference"]
    structures = []
    data, sources = None, [subject]
    construction = inspected["construction_artifacts"]
    representation_data = None
    if construction["availability"] == "retained_v3":
        stratum = construction["references"]["stratum"]
        body = loads_exact_json(read_retained_artifact(retained_root, stratum).decode("utf-8"))["body"]
        # Recorded coordinates are a proposed group map, not proof or a
        # family-name dispatch. The complete N predicate below must pass.
        try:
            factors, coordinates = body["group_decomposition"], body["label_coordinates"]
            if (type(factors) is list and factors and
                    all(type(x) is str and re.fullmatch(r"Z/[1-9][0-9]*", x) for x in factors) and
                    type(coordinates) is list):
                mapping = {row["label"]: row["coordinate"] for row in coordinates}
                if len(mapping) == len(coordinates):
                    data = {"cyclic_orders": [int(x[2:]) for x in factors],
                            "label_coordinates": mapping}
                    sources.append(stratum)
        except (KeyError, TypeError, ValueError):
            pass  # No supported source coordinates; not a category verdict.
        construction_reference = construction["references"]["construction"]
        recorded_body = loads_exact_json(read_retained_artifact(
            retained_root, construction_reference).decode("utf-8"))["body"]
        representation_data = recorded_body.get("representation_data")
        if representation_data is not None:
            if (type(representation_data) is not dict or
                    type(representation_data.get("group")) is not dict or
                    type(representation_data.get("simple_modules")) is not list):
                raise ValueError("Recorded representation metadata is malformed; category validity is unchanged.")
            structures.append({
                "kind": "representation_construction", "role": "construction_group_and_modules",
                "data": representation_data, "sources": [subject, construction_reference],
                "checks": [{"predicate": "recorded_construction_data_binding", "status": "passed",
                            "subject": subject,
                            "scope": "Exact recorded construction bytes bound to this complete presentation; "
                                     "not independent representation verification, a group-identification certificate, "
                                     "categorical action or physical symmetry."}],
            })
    if data is None and len(spec["labels"]) == 4:
        # A presentation-order coordinate choice, not a constructor-generator
        # map or canonical identity. Qualify it against actual N, not names.
        nonunit = [a for a in spec["labels"] if a != spec["unit"]]
        data = {"cyclic_orders": [2, 2], "label_coordinates": {
            spec["unit"]: [0, 0], **dict(zip(nonunit, ([1, 0], [0, 1], [1, 1])))}}
    if data is not None:
        try:
            check = check_finite_abelian_fusion_labels(inspected["complete_spec_raw"], subject, data)
        except CompleteScalarSpecRejected:
            pass  # Unsupported enrichment, not a negative category result.
        else:
            structures.append({"kind": "finite_abelian_group", "role": "fusion_labels",
                               "data": data, "sources": sources, "checks": [check]})
    for kind, role, query in (
            ("finite_group", "invertible_objects", invertible_fusion_group),
            ("fusion_grading", "adjoint_and_universal_grading", fusion_grading)):
        data = query(spec)
        structures.append({
            "kind": kind, "role": role, "data": data, "sources": [subject],
            "checks": [{"predicate": "complete_N_derived_" + role,
                        "status": "passed", "subject": subject, "scope": data["scope"]}],
        })
    try:
        braiding = braiding_transparency(spec, allow_native=False)
    except ExactProductRequiresNative:
        pass  # Optional diagnostic uncomputed, not absent braiding or invalid data.
    else:
        structures.append({
            "kind": "scalar_braiding", "role": "double_braiding",
            "data": braiding, "sources": [subject],
            "checks": [{"predicate": "complete_N_R_scalar_double_braiding",
                        "status": "passed", "subject": subject, "scope": braiding["scope"]}],
        })
    return {
        "status": "development_category_input_not_a_tqft_target",
        "read_boundary": {
            "reopen": "autotqft.evidence.finite_symmetry.reopen",
            "inspect": "autotqft.evidence.finite_symmetry.inspect_retained_result",
            "scope": "Validated retained proof/identity joins; no new category verification or physical interpretation.",
            "construction": ("historical_constructor_replay" if
                             inspected["construction_artifacts"]["availability"] == "not_retained_in_v2"
                             else "recorded_bytes_only"),
        },
        "retained_result_reference": inspected["result_reference"],
        "retained_result": inspected["result"],
        "source_candidate": loads_exact_json(
            inspected["source_candidate_raw"].decode("utf-8")),
        "source_parameter": loads_exact_json(
            inspected["source_parameter_raw"].decode("utf-8")),
        "complete_presentation": spec,
        "construction_context": {
            "subject": subject, "structures": structures, "relations": [],
            "recorded_construction": construction,
            "scope": "Complete N-derived invertible group, adjoint subcategory and universal grading, conditional on the retained category proof; all-label abelian coordinates where checked. Exact scalar double-braiding diagnostics are included only when all products stay in the qualified rational/48th-root domain without native execution; omission means uncomputed, not trivial or absent braiding. These groups are distinct, not construction-group identifications or physical symmetry actions. No new F/R coherence, ribbon or physical qualification. Recorded references resolve in the retained root, not automatically in a prepared task." + (
                " Separately supplied construction-group/module data carries its original recorded-byte binding, "
                "not an additional mathematical or physical verification. Underlying module bases are not fusion-space metrics."
                if representation_data is not None else ""),
        },
        "presentation_summary": {
            "schema": spec["schema"],
            "indexing": spec["indexing"],
            "completeness": "complete_N_F_R",
            "rank": len(spec["labels"]),
            "labels": spec["labels"],
            "unit": spec["unit"],
            "stored_coordinate_counts": {
                "N": len(spec["N"]), "F": len(spec["F"]), "R": len(spec["R"]),
            },
        },
        "presentation_conventions": {
            "N": "Rows [a,b,c,multiplicity]; omitted triples have zero multiplicity.",
            "F": "Keys a|b|c|d|e|f connect (a*b->e,e*c->d) and (b*c->f,a*f->d), in the stored gauge.",
            "R": "Keys a|b|c give braiding a,b in output channel c, in the same gauge.",
            "unit_normalization": "Unit F/R coordinates are 1 and omitted; all nonunit admissible coordinates are stored.",
            "exact_values": "Preserve spec@v3 rat or indexed algebraic-root objects, including root order/index; no decimal substitution.",
            "construction": "Source parameters are category construction coordinates, not imposed microscopic symmetries or a lattice construction certificate.",
        },
        "physical_interpretation": {
            "status": "not_assessed_by_this_export",
            "scope": "A complete braided presentation alone does not select a physical TQFT or assert an obstruction to realization.",
            "next_checks_if_required_by_the_study": [
                "compatible positive unitary structure and pivotal/ribbon convention",
                "braiding degeneracy, transparent sector and bosonic or spin interpretation",
                "dimension, orientation, anomaly/boundary and invertible-sector scope",
                "actual construction input-to-output relation and its target comparison",
            ],
            "predictions": "Physical predictions for quantum dimensions, entropy constants, ground-space counts and modular/response data require the corresponding qualified interpretation.",
        },
    }


def check_category_input(original, current):
    """Check an immutable task view against a freshly qualified public export.

    Complete data, origins, conventions and retained evidence stay exact.
    Construction context may gain entries or a different valid coordinate
    choice. Recheck historical group claims against N instead of requiring the
    current export to choose them again. No task bytes or evidence are updated.
    The caller must obtain current through export_category_input.
    """
    if canonical_bytes(original) == canonical_bytes(current):
        return
    previous, exported = deepcopy(original), deepcopy(current)
    context = previous.pop("construction_context", None)
    present = exported.pop("construction_context", None)
    if context is None:
        # Tasks before construction enrichment omitted these two annotations.
        exported.get("presentation_summary", {}).pop("completeness", None)
        exported.get("read_boundary", {}).pop("construction", None)
    if canonical_bytes(previous) != canonical_bytes(exported):
        raise ValueError("Proposal target differs from its publicly reopened category.")
    if context is None:
        return
    if (not isinstance(context, dict) or not isinstance(present, dict) or
            set(context) != {"subject", "structures", "relations", "recorded_construction", "scope"} or
            any(canonical_bytes(context[k]) != canonical_bytes(present[k]) for k in ("subject", "recorded_construction")) or
            not isinstance(context["scope"], str) or not context["scope"].strip() or
            not isinstance(context["structures"], list) or not isinstance(context["relations"], list) or
            any(relation not in present["relations"] for relation in context["relations"])):
        raise ValueError("Proposal target construction evidence differs or is unsupported.")
    subject = context["subject"]
    available = [subject, *context["recorded_construction"]["references"].values()]
    for structure in context["structures"]:
        if any(canonical_bytes(structure) == canonical_bytes(item) for item in present["structures"]):
            continue  # Already qualified by the current public exporter.
        if (not isinstance(structure, dict) or
                set(structure) != {"kind", "role", "data", "sources", "checks"} or
                structure["kind"] != "finite_abelian_group" or structure["role"] != "fusion_labels" or
                not isinstance(structure["sources"], list) or subject not in structure["sources"] or
                any(source not in available for source in structure["sources"])):
            raise ValueError("Proposal target construction structure is unsupported or has changed sources.")
        checked = check_finite_abelian_fusion_labels(
            canonical_bytes(original["complete_presentation"]), subject, structure["data"])
        if structure["checks"] != [checked]:
            raise ValueError("Proposal target group claim differs from its complete-N check.")


def presentation_slice(category, kind, labels):
    """Navigate the public complete scalar presentation without decoding roots.

    Multiplicity-one vertices may have several intermediate channels. Preserve
    those ordered bases and every matrix entry. This view does not reverify
    coherence, choose a gauge, identify categories or derive physical data.
    """
    spec = category["complete_presentation"]
    if (spec.get("schema") != "spec@v3" or spec.get("indexing") != "scalar@v1"
            or spec.get("multiplicity_free") is not True):
        raise ValueError("This view requires the public complete multiplicity-free scalar presentation.")
    lengths = {"fusion": 2, "F": 4, "R": 3}
    if kind not in lengths or len(labels) != lengths[kind] or any(a not in spec["labels"] for a in labels):
        raise ValueError("Select existing labels: fusion(a,b), F(a,b,c,d) or R(a,b,c).")
    multiplicities = {(a, b, c): n for a, b, c, n in spec["N"]}
    result = {"kind": kind, "labels": list(labels), "presentation_subject": category.get("construction_context", {}).get("subject"),
              "scope": "Exact stored gauge and presentation label order; navigation only, no new mathematical or physical qualification."}
    if kind == "fusion":
        a, b = labels
        return {**result, "outputs": [{"label": c, "multiplicity": multiplicities[a, b, c]}
            for c in spec["labels"] if multiplicities.get((a, b, c), 0)]}
    if kind == "R":
        a, b, c = labels
        allowed = bool(multiplicities.get((a, b, c), 0))
        return {**result, "admissible": allowed,
                "value": (deepcopy({"rat": [1, 1]} if spec["unit"] in (a, b) else spec["R"]["|".join(labels)])
                          if allowed else None)}
    a, b, c, d = labels
    left = [e for e in spec["labels"] if multiplicities.get((a, b, e), 0) and multiplicities.get((e, c, d), 0)]
    right = [f for f in spec["labels"] if multiplicities.get((b, c, f), 0) and multiplicities.get((a, f, d), 0)]
    return {**result, "left_channels": left, "right_channels": right,
            "axes": "Rows e label (a*b->e,e*c->d); columns f label (b*c->f,a*f->d). Entries are the stored F[a|b|c|d|e|f].",
            "matrix": [[deepcopy({"rat": [1, 1]} if spec["unit"] in (a, b, c) else
                                   spec["F"]["|".join((a, b, c, d, e, f))]) for f in right] for e in left]}


def render_category_input(document):
    """Make the same complete input inspectable without a separate data model."""
    summary = document["presentation_summary"]
    result = document["retained_result"]
    counts = summary["stored_coordinate_counts"]
    # JSON strings quote source-controlled text in the review view.
    quote = lambda value: json.dumps(value, ensure_ascii=False)
    raw = json.dumps(document, indent=2, ensure_ascii=False, allow_nan=False)
    context_lines = []
    context = document.get("construction_context")
    if context is not None:
        context_lines = ["## Construction context", "",
                         "Recorded construction: " + quote(context["recorded_construction"]["availability"]) + "."]
        for structure in context["structures"]:
            context_lines.extend([
                "Structure role: " + quote(structure["role"]) + ".",
                "Exact structure data: " + quote(structure["data"]) + ".",
                "Check scope: " + quote(structure["checks"][0]["scope"]) + ".",
            ])
        context_lines.extend(["Scope: " + quote(context["scope"]), ""])
    return "\n".join([
        "# Category input for realization proposals", "",
        "Status: development input; physical TQFT interpretation is not assessed.", "",
        f"Result: {quote(result['result_id'])}",
        f"Retained format: {quote(result['schema'])}",
        f"Category identity: {quote(result['body']['braided_category_identity']['id'])}",
        f"Rank: {summary['rank']}; unit: {quote(summary['unit'])}.",
        f"Labels in presentation order: {quote(summary['labels'])}.",
        f"Stored coordinates: N={counts['N']}, F={counts['F']}, R={counts['R']}.",
        f"Constructor route: {quote(result['body']['constructor_route'])}.",
        f"Proposal origin: {quote(document['source_candidate']['body']['origin'])}.", "",
        "The complete input below preserves all exact coefficients, parameters,",
        "origin and recorded evidence references. Keep the original retained root",
        "for proof reopening; this view is not a portable evidence archive.", "",
        "No S/T, entropy constant, low-energy phase or novelty claim is inferred.", "",
        *context_lines,
        "## Complete input", "", "```json", raw, "```", "",
    ])


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("retained_root", type=Path)
    parser.add_argument("--format", choices=("json", "markdown"), default="json")
    parser.add_argument("--output", type=Path, help="Fresh output file; default stdout.")
    args = parser.parse_args(argv)
    try:
        if (args.output is not None and
                args.output.resolve().is_relative_to(args.retained_root.resolve())):
            parser.error("Output must be outside the retained result directory.")
        document = export_category_input(args.retained_root)
        text = (render_category_input(document) if args.format == "markdown" else
                json.dumps(document, indent=2, ensure_ascii=False, allow_nan=False) + "\n")
        if args.output is None:
            print(text, end="")
        else:
            with args.output.open("x", encoding="utf-8") as stream:
                stream.write(text)
    except (FiniteSymmetryVerifiedCategoryRejected, OSError) as exc:
        parser.exit(2, f"Category input export failed: {exc}\n")


if __name__ == "__main__":
    main()
