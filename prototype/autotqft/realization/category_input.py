"""Export retained category data for proposal development through public readers.

The view is provisional consumer input, not a registered TQFT presentation,
an admission record or a standalone replacement for the retained evidence.
Finite-symmetry terminals retain their scoped identity; complete proof roots
supply N/F or N/F/R without inventing identity or provenance.
"""

from __future__ import annotations

import argparse
from copy import deepcopy
import json
from pathlib import Path
import re

from autotqft.backends.algebraic_products import ExactProductRequiresNative
from autotqft.evidence.exact_json import loads_exact_json, loads_source_json, same_source_value
from autotqft.evidence import category as CATEGORY, category_properties as PROPERTIES
from autotqft.identity.spine import braiding_transparency, fusion_grading, invertible_fusion_group
from autotqft.verification.scalar_spec import (
    CompleteScalarSpecRejected,
    finite_abelian_fusion_labels,
)


def export_category_input(retained_root, *, properties=None):
    """Export the checked category view; see :func:`read_category_input`."""
    return read_category_input(retained_root, properties=properties)[0]


def read_category_input(retained_root, *, properties=None):
    """Reopen one immutable result and preserve its data, origin and claim scope.

    Reopening validates recorded proof and identity joins; this function does
    not rerun the category verifier or infer physical structures. The optional group
    enrichment checks only N against explicitly supplied group coordinates.
    Return the view and the exact artifact bytes from this same checked read.
    The original retained root remains necessary for each later evidence read;
    this call-local snapshot is not a cache or independent proof authority.
    No method, family name or selected target determines acceptance here.
    """
    document, artifacts, _ = read_category_snapshot(retained_root, properties=properties)
    return document, artifacts


def read_category_snapshot(retained_root, *, properties=None):
    """Also return the checked proof and parsed spec for operations in the same task."""
    inspected = CATEGORY.read(retained_root)
    proof_only = "provenance" not in inspected
    braided = inspected["proposition_profile"] == "braided-fusion-category-validity@v1"
    spec = loads_source_json(inspected["complete_spec_raw"], "complete category input")
    subject = inspected["complete_presentation_reference"]
    received = (PROPERTIES.inspect_record(properties,
        category_reference=inspected["result_reference"], presentation_reference=subject,
        spec=spec, braided=braided) if properties is not None else None)
    structures = []
    data, sources = None, [subject]
    construction = inspected["construction_artifacts"]
    representation_data = None
    if "construction" in inspected:
        construction_reference = construction["references"]["construction"]
        recorded_body = inspected["construction"]
        # Recorded coordinates are a proposed group map, not proof or a
        # family-name dispatch. The complete N predicate below must pass.
        try:
            factors, coordinates = recorded_body["group_decomposition"], recorded_body["label_coordinates"]
            if (type(factors) is list and factors and
                    all(type(x) is str and re.fullmatch(r"Z/[1-9][0-9]*", x) for x in factors) and
                    type(coordinates) is list):
                mapping = {row["label"]: row["coordinate"] for row in coordinates}
                if len(mapping) == len(coordinates):
                    data = {"cyclic_orders": [int(x[2:]) for x in factors],
                            "label_coordinates": mapping}
                    sources.append(construction_reference)
        except (KeyError, TypeError, ValueError):
            pass  # No supported source coordinates; not a category verdict.
        representation_data = recorded_body.get("representation_data")
        if (type(representation_data) is not dict or
                type(representation_data.get("group")) is not dict or
                type(representation_data.get("simple_modules")) is not list):
            # This optional view has a narrower shape than recorded construction
            # bytes. Keep those bytes readable without promoting malformed data
            # to typed group/module information or rejecting the complete proof.
            representation_data = None
        else:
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
            check = dict(finite_abelian_fusion_labels(spec, data), subject=deepcopy(subject))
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
    transparency = (received["assessment"]["checks"].get("transparency", {})
                    if received is not None else {})
    if braided and transparency.get("outcome") == "PROVED":
        # This retained predicate supplies the complete center, not necessarily
        # every monodromy entry or pairwise centralizer. Do not recompute it or
        # invent the additional diagnostics of braiding_transparency().
        structures.append({
            "kind": "braiding_center", "role": "transparent_objects",
            "data": {"transparent_simple_objects": transparency["data"]["transparent_simple_objects"]},
            "sources": [subject, received["reference"]],
            "checks": [{"predicate": "retained_complete_double_braiding", "status": "passed",
                        "subject": subject, "scope": "Original complete transparency predicate on this braiding; no additional monodromy, ribbon or physical qualification."}],
        })
    elif braided:
        try:
            braiding = braiding_transparency(spec, allow_native=False)
        except ExactProductRequiresNative:
            pass  # Optional diagnostic uncomputed, not absent braiding or invalid data.
        else:
            indexing = "scalar" if spec["indexing"] == "scalar@v1" else "matrix"
            structures.append({
                "kind": indexing + "_braiding", "role": "double_braiding",
                "data": braiding, "sources": [subject],
                "checks": [{"predicate": "complete_N_R_" + indexing + "_double_braiding",
                            "status": "passed", "subject": subject, "scope": braiding["scope"]}],
            })
    document = {
        "status": "development_category_input_not_a_tqft_target",
        "read_boundary": {
            "reopen": "autotqft.evidence.finite_symmetry.reopen",
            "inspect": "autotqft.evidence.finite_symmetry.inspect_retained_result",
            "scope": "Validated retained proof/identity joins; no new category verification or physical interpretation.",
            "construction": "recorded_bytes_only",
        },
        "retained_result_reference": inspected["result_reference"],
        "retained_result": inspected["result"],
        "retained_members": inspected["members"],
        "source_candidate": (None if proof_only else loads_exact_json(
            inspected["provenance"]["candidate_raw"].decode("utf-8"))),
        "source_parameter": (None if proof_only else loads_exact_json(
            inspected["provenance"]["parameter_raw"].decode("utf-8"))),
        "complete_presentation": spec,
        "construction_context": {
            "subject": subject, "structures": structures, "relations": [],
            "recorded_construction": construction,
            "scope": "Complete N-derived invertible group, adjoint subcategory and universal grading, conditional on the retained category proof; all-label abelian coordinates where checked. Exact double-braiding diagnostics use scalar rational/48th-root products or complete matrix contractions in the selected rational/small-field domain without native execution; omission means uncomputed, not trivial or absent braiding. These groups are distinct, not construction-group identifications or physical symmetry actions. No new F/R coherence, ribbon or physical qualification. Recorded references resolve in the retained root, not automatically in a prepared task." + (
                " Separately supplied construction-group/module data carries its original recorded-byte binding, "
                "not an additional mathematical or physical verification. Underlying module bases are not fusion-space metrics."
                if representation_data is not None else ""),
        },
        "presentation_summary": {
            "schema": spec["schema"],
            "indexing": spec["indexing"],
            "completeness": "complete_N_F_R" if braided else "complete_N_F",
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
            "exact_values": "Preserve spec@v3 rational/indexed-root values and, when supplied, coefficient_field with ascending rational power coordinates. Its exact root fixes the shared embedding; no decimal substitution or per-value re-encoding.",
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
    if proof_only:
        document["read_boundary"] = {
            "reopen": "autotqft.evidence.category.read",
            "scope": "Complete positive original proof, including its required parent evidence; without fresh algebra, identity or physical interpretation.",
            "construction": "recorded_bytes_only" if "construction" in inspected else construction["availability"],
        }
        document["identity_status"] = "not_computed"
        if "construction" not in inspected:
            document["construction_context"]["scope"] = (
                "Complete N-derived groups and grading, conditional on the original full proof. "
                "Optional complete double-braiding diagnostics use the selected local exact arithmetic; "
                "omission means uncomputed, not trivial or absent braiding. "
                "No construction provenance, metric, categorical action, identity or physical symmetry is inferred.")
    elif inspected["result"]["body"]["braided_category_identity"] is None:
        document["identity_status"] = "not_computed"
    if not proof_only:
        document["source_mode"] = inspected["provenance"]["mode"]
    if spec["indexing"] == "multiplicity@v2":
        document["presentation_conventions"].update(
            F="Keys a|b|c|d|e|f|alpha|beta|gamma|delta; source-row (e,alpha,beta), target-column (f,gamma,delta), with bounds N_ab^e,N_ec^d,N_bc^f,N_af^d. All entries including zeros preserve the recorded gauge.",
            R="Keys a|b|c|alpha|beta; source-row alpha<=N_ab^c and target-column beta<=N_ba^c, in the same gauge.",
            unit_normalization="Missing unit coordinates are Kronecker identity blocks, not all-ones matrices; recorded coordinates are unchanged.")
    if not braided:
        document["presentation_conventions"]["R"] = "No braiding is supplied or proved; absence is not nonexistence."
        document["physical_interpretation"]["scope"] = (
            "Complete fusion N/F is a construction input, not a braided target or an identification of its center. "
            "Unitary/pivotal structure and a relation to any physical target require separate qualification.")
    if "construction" in inspected and representation_data is None:
        document["construction_context"]["scope"] += (
            " No supported group/module metadata view is supplied; original construction bytes remain readable.")
    if spec["indexing"] == "scalar@v1" and any(
            spec["unit"] in key.split("|")[:arity]
            for table, arity in (("F", 3), ("R", 2)) for key in spec[table]):
        document["presentation_conventions"]["unit_normalization"] = (
            "Missing unit F/R coordinates are 1; explicit recorded coordinates are preserved. All nonunit admissible coordinates are stored.")
    artifacts = dict(inspected["artifact_bytes"])
    if received is not None:
        document["mathematical_properties"] = property_view(received)
        artifacts[received["reference"]["artifact_id"]] = properties.raw
        document["construction_context"]["scope"] += (
            " The explicitly selected original property supplement supplies its own predicate scope; "
            "its derived properties/tags are not additional evidence or physical predictions.")
    return document, artifacts, (inspected, spec)


def property_view(received):
    """Compact derived view; the original check/witness bytes stay separate."""
    return {"reference": received["reference"],
            "properties": received["assessment"]["properties"], "tags": received["tags"]}


def selected_properties(category, resources):
    """Receive the explicitly selected original from existing task resources.

    Resource names and display tags do not confer authority. The original
    record binding must match the category view; its parent association is
    checked by the public exporter/interpretation consumer.
    """
    selected = category.get("mathematical_properties")
    if selected is None:
        return None
    index = loads_source_json(resources["construction-context.json"], allow_float=True)
    rows = [row for row in index["resources"] if row["role"] == "category_properties"]
    if len(rows) != 1 or rows[0]["reference"] != selected["reference"]:
        raise ValueError("Selected category properties are missing or have changed bindings.")
    record = PROPERTIES.PropertyRecord.load(resources[rows[0]["resource"]])
    if record.reference != selected["reference"]:
        raise ValueError("Selected category properties differ from their original record.")
    return record


def read_category_artifacts(retained_root, references):
    """Read advertised members of either existing archive, without new algebra."""
    return CATEGORY.read_artifacts(retained_root, references)


def check_category_input(original, current):
    """Check an immutable task view against a freshly qualified public export.

    Complete data, their machine-declared indexing, origins and retained
    evidence stay exact. The caller binds the original task bytes; this check
    does not require today's reader descriptions to reproduce those bytes.
    Rendered conventions remain original explanatory material, not a second
    mathematical convention overriding the proved presentation's schema/indexing.
    Construction context may gain entries or a different valid coordinate
    choice. Recheck historical group claims against N instead of requiring the
    current export to choose them again. Optional diagnostic availability and
    explanatory scope text are not evidence identity. Return historical
    diagnostics that could not be rechecked; they remain recorded inputs, not
    newly qualified results. No task bytes or evidence are updated. The caller
    must obtain current through export_category_input.
    """
    # Compare original values and types, not canonical-identity Unicode policy.
    if same_source_value(original, current):
        return []
    fields = ("status", "retained_result_reference", "retained_result",
              "source_candidate", "source_parameter", "complete_presentation",
              "source_mode", "identity_status", "mathematical_properties")
    if any((key in original) != (key in current) or
           not same_source_value(original.get(key), current.get(key))
           for key in fields):
        raise ValueError("Proposal target differs from its publicly reopened category.")
    if "retained_members" in original and not same_source_value(original["retained_members"], current["retained_members"]):
        raise ValueError("Proposal target advertises changed original category members.")
    context, present = original.get("construction_context"), current.get("construction_context")
    previous = deepcopy(original.get("presentation_summary", {}))
    exported = deepcopy(current.get("presentation_summary", {}))
    if 'completeness' not in previous:
        # The earlier view omitted this derived annotation, not complete data.
        exported.pop("completeness", None)
    if (not same_source_value(previous, exported) or
            original.get("physical_interpretation", {}).get("status") !=
            current.get("physical_interpretation", {}).get("status")):
        raise ValueError("Proposal target differs from its publicly reopened category.")
    if context is None:
        return []
    if (not isinstance(context, dict) or not isinstance(present, dict) or
            set(context) != {"subject", "structures", "relations", "recorded_construction", "scope"} or
            not same_source_value(context["subject"], present["subject"]) or
            not isinstance(context["recorded_construction"], dict) or
            not isinstance(present["recorded_construction"], dict) or
            not same_source_value(context["recorded_construction"].get("references"),
                                  present["recorded_construction"].get("references")) or
            not isinstance(context["scope"], str) or not context["scope"].strip() or
            not isinstance(context["structures"], list) or not isinstance(context["relations"], list) or
            any(relation not in present["relations"] for relation in context["relations"])):
        raise ValueError("Proposal target construction evidence differs or is unsupported.")
    # Original selected bytes remain binding. Availability and error diagnostics
    # for unbound optional context do not change the proved category or target.
    subject = context["subject"]
    available = [subject, *context["recorded_construction"]["references"].values()]
    if "mathematical_properties" in current:
        available.append(current["mathematical_properties"]["reference"])
    uncomputed = []

    def meaning(structure):
        """Compare scientific fields and bindings, not generated prose."""
        item = deepcopy(structure)
        if (not isinstance(item, dict) or
                set(item) != {"kind", "role", "data", "sources", "checks"} or
                not isinstance(item["data"], dict) or not isinstance(item["checks"], list) or
                any(not isinstance(check, dict) for check in item["checks"])):
            raise ValueError("Proposal target construction structure is malformed.")
        for record in [item["data"], *item.get("checks", [])]:
            if "scope" in record:
                if not isinstance(record["scope"], str) or not record["scope"].strip():
                    raise ValueError("Proposal target construction scope is malformed.")
                del record["scope"]
        return item

    for structure in context["structures"]:
        previous_meaning = meaning(structure)
        if any(same_source_value(previous_meaning, meaning(item)) for item in present["structures"]):
            continue  # Already qualified by the current public exporter.
        if (not isinstance(structure, dict) or
                set(structure) != {"kind", "role", "data", "sources", "checks"} or
                not isinstance(structure["sources"], list) or subject not in structure["sources"] or
                any(source not in available for source in structure["sources"])):
            raise ValueError("Proposal target construction structure is unsupported or has changed sources.")
        if structure["kind"] == "finite_abelian_group" and structure["role"] == "fusion_labels":
            checked = dict(finite_abelian_fusion_labels(
                original["complete_presentation"], structure["data"]), subject=subject)
            if not same_source_value(previous_meaning, meaning(dict(structure, checks=[checked]))):
                raise ValueError("Proposal target group claim differs from its complete-N check.")
            continue
        indexing = "scalar" if original["complete_presentation"]["indexing"] == "scalar@v1" else "matrix"
        if (structure["kind"] == indexing + "_braiding" and structure["role"] == "double_braiding" and
                original["presentation_summary"]["completeness"] == "complete_N_F_R" and
                not any(item["role"] == "double_braiding" for item in present["structures"])):
            expected = dict(structure, sources=[subject], checks=[{
                "predicate": "complete_N_R_" + indexing + "_double_braiding",
                "status": "passed", "subject": subject}])
            if not same_source_value(previous_meaning, meaning(expected)):
                raise ValueError("Proposal target historical diagnostic has changed bindings or checks.")
            uncomputed.append({"kind": structure["kind"], "role": structure["role"],
                "subject": subject, "status": "uncomputed",
                "scope": "Historical diagnostic retained without current requalification; original complete category evidence was reopened. Not a negative category or physical result."})
            continue
        raise ValueError("Proposal target construction structure is unsupported or has changed scientific data.")
    return uncomputed


def presentation_slice(category, kind, labels):
    """Navigate complete scalar/matrix data without decoding roots or regauging.

    Multiplicity-one vertices may have several intermediate channels. Preserve
    those ordered bases and every matrix entry. This view does not reverify
    coherence, choose a gauge, identify categories or derive physical data.
    """
    spec = category["complete_presentation"]
    if (spec.get("schema") != "spec@v3" or
            spec.get("indexing") not in {"scalar@v1", "multiplicity@v2"}):
        raise ValueError("This view requires a public complete exact spec@v3 presentation.")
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
        if category.get("presentation_summary", {}).get("completeness") == "complete_N_F":
            return {**result, "availability": "not_supplied_in_fusion_profile",
                    "admissible": allowed, "value": None}
        if spec["indexing"] == "multiplicity@v2":
            source = list(range(1, multiplicities.get((a, b, c), 0) + 1))
            target = list(range(1, multiplicities.get((b, a, c), 0) + 1))
            return {**result, "admissible": bool(source and target),
                    "source_basis": source, "target_basis": target,
                    "axes": "Rows alpha in Hom(a*b,c); columns beta in Hom(b*a,c), in the recorded basis-expansion convention.",
                    "matrix": [[deepcopy(spec["R"].get("|".join((*labels, str(i), str(j))),
                        {"rat": [int(i == j), 1]})) if spec["unit"] in (a, b) else
                        deepcopy(spec["R"]["|".join((*labels, str(i), str(j)))])
                        for j in target] for i in source]}
        return {**result, "admissible": allowed,
                "value": (deepcopy({"rat": [1, 1]} if spec["unit"] in (a, b) else spec["R"]["|".join(labels)])
                          if allowed else None)}
    a, b, c, d = labels
    scalar = spec["indexing"] == "scalar@v1"
    left = [[e, alpha, beta] for e in spec["labels"]
            for alpha in range(1, multiplicities.get((a, b, e), 0) + 1)
            for beta in range(1, multiplicities.get((e, c, d), 0) + 1)]
    right = [[f, gamma, delta] for f in spec["labels"]
             for gamma in range(1, multiplicities.get((b, c, f), 0) + 1)
             for delta in range(1, multiplicities.get((a, f, d), 0) + 1)]
    matrix = []
    for e, alpha, beta in left:
        row = []
        for f, gamma, delta in right:
            key = "|".join((a, b, c, d, e, f, *(() if scalar else map(str, (alpha, beta, gamma, delta)))))
            if key in spec["F"]:
                value = spec["F"][key]
            elif spec["unit"] in (a, b, c):
                # Identity of the surviving fusion basis, not of object
                # labels and not an all-ones multiplicity block.
                i, j = ((beta, gamma) if a == spec["unit"] else
                        (beta, delta) if b == spec["unit"] else (alpha, delta))
                value = {"rat": [int(i == j), 1]}
            else:
                raise ValueError("Missing nonunit coordinate in complete input.")
            row.append(deepcopy(value))
        matrix.append(row)
    if not scalar:
        return {**result, "left_basis": left, "right_basis": right,
                "axes": "Rows (e,alpha,beta) in (a*b->e,e*c->d); columns (f,gamma,delta) in (b*c->f,a*f->d), one-based multiplicity indices.",
                "matrix": matrix}
    return {**result, "left_channels": [e for e, _, _ in left], "right_channels": [f for f, _, _ in right],
            "axes": "Rows e label (a*b->e,e*c->d); columns f label (b*c->f,a*f->d). Entries are the stored F[a|b|c|d|e|f].",
            "matrix": matrix}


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
    identity = result.get("body", {}).get("braided_category_identity")
    source = document.get("source_candidate")
    return "\n".join([
        "# Category input for realization proposals", "",
        "Status: development input; physical TQFT interpretation is not assessed.", "",
        f"Result: {quote(document['retained_result_reference']['artifact_id'])}",
        f"Retained format: {quote(result.get('format', result.get('schema')))}",
        f"Category identity: {quote(identity['id'] if identity else 'not_computed')}",
        f"Rank: {summary['rank']}; unit: {quote(summary['unit'])}.",
        f"Labels in presentation order: {quote(summary['labels'])}.",
        f"Stored coordinates: N={counts['N']}, F={counts['F']}, R={counts['R']}.",
        f"Constructor route: {quote(result.get('body', {}).get('constructor_route'))}.",
        f"Proposal origin: {quote(source['body']['origin'] if source else None)}.", "",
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
    parser.add_argument("--category-properties", type=Path, help="Explicit original optional property record; never a category admission gate.")
    args = parser.parse_args(argv)
    try:
        if (args.output is not None and
                args.output.resolve().is_relative_to(args.retained_root.resolve())):
            parser.error("Output must be outside the retained result directory.")
        properties = (PROPERTIES.PropertyRecord.load(args.category_properties.read_bytes())
                      if args.category_properties is not None else None)
        document = export_category_input(args.retained_root, properties=properties)
        text = (render_category_input(document) if args.format == "markdown" else
                json.dumps(document, indent=2, ensure_ascii=False, allow_nan=False) + "\n")
        if args.output is None:
            print(text, end="")
        else:
            with args.output.open("x", encoding="utf-8") as stream:
                stream.write(text)
    except (ValueError, OSError) as exc:
        parser.exit(2, f"Category input export failed: {exc}\n")


if __name__ == "__main__":
    main()
