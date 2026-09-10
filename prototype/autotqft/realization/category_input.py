"""Export retained category data for proposal development through public readers.

The view is provisional consumer input, not a registered TQFT presentation,
an admission record or a standalone replacement for the retained evidence.
Only the finite-symmetry reader's complete scalar braided domain is supported.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from autotqft.evidence.exact_json import loads_exact_json
from autotqft.evidence.finite_symmetry import (
    FiniteSymmetryVerifiedCategoryRejected,
    inspect_retained_result,
    reopen,
)


def export_category_input(retained_root):
    """Reopen one immutable result and preserve its data, origin and claim scope.

    Reopening validates recorded proof and identity joins; this function does
    not rerun category algebra or infer additional physical structures. The
    original retained root remains necessary to reopen the complete evidence.
    No method, family name or selected target determines acceptance here.
    """
    summary = reopen(retained_root)
    inspected = inspect_retained_result(retained_root, summary)
    spec = loads_exact_json(inspected["complete_spec_raw"].decode("utf-8"))
    return {
        "status": "development_category_input_not_a_tqft_target",
        "read_boundary": {
            "reopen": "autotqft.evidence.finite_symmetry.reopen",
            "inspect": "autotqft.evidence.finite_symmetry.inspect_retained_result",
            "scope": "Validated retained proof/identity joins; no new category verification or physical interpretation.",
        },
        "retained_result_reference": inspected["result_reference"],
        "retained_result": inspected["result"],
        "source_candidate": loads_exact_json(
            inspected["source_candidate_raw"].decode("utf-8")),
        "source_parameter": loads_exact_json(
            inspected["source_parameter_raw"].decode("utf-8")),
        "complete_presentation": spec,
        "presentation_summary": {
            "schema": spec["schema"],
            "indexing": spec["indexing"],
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


def render_category_input(document):
    """Make the same complete input inspectable without a separate data model."""
    summary = document["presentation_summary"]
    result = document["retained_result"]
    counts = summary["stored_coordinate_counts"]
    # JSON strings quote source-controlled text in the review view.
    quote = lambda value: json.dumps(value, ensure_ascii=False)
    raw = json.dumps(document, indent=2, ensure_ascii=False, allow_nan=False)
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
