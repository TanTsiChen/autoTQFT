"""Constructive fusion-category existence witnesses, not trusted N tables.

The shared exact representation constructor reconstructs every tensor
decomposition for Rep(D(S3)) and the odd dihedral group D_11 of order 22.
This reader checks full subcategory closure and the declared based-ring map.
Complete F/R construction and its independent verification are separate
consumers; old N-only fixtures and completed database bytes stay unchanged.
"""
import hashlib
import json
import os

import db_schema
from autotqft.completion import representations as REP


_SIMPLES = ("A", "B", "C", "D", "E", "F", "G", "H")
_R6_015_SIMPLE_MAP = {
    "1": "A",
    "2": "B",
    "3": "C",
    "4": "F",
    "5": "G",
    "6": "H",
}
_D11_SIMPLES = ("A", "B", "V1", "V2", "V3", "V4", "V5")
_R7_016_SIMPLE_MAP = {
    "1": "A",
    "2": "B",
    "3": "V1",
    "4": "V3",
    "5": "V5",
    "6": "V4",
    "7": "V2",
}



def verify_realization(path_or_doc):
    """Verify a constructive realization and return its exact proof summary."""
    doc = (
        json.load(open(path_or_doc))
        if isinstance(path_or_doc, (str, bytes))
        else path_or_doc
    )
    db_schema.validate_fusion_realization(doc)
    labels = list(doc["labels"])
    unit = doc["unit"]
    if unit not in labels:
        raise ValueError("realization tensor unit is not a label")
    simple_map = doc["construction"]["simple_map"]
    if set(simple_map) != set(labels):
        raise ValueError("realization simple map does not cover every label")
    if len(set(simple_map.values())) != len(labels):
        raise ValueError("realization simple map is not injective")
    if simple_map[unit] != "A":
        raise ValueError("realization tensor unit does not map to the vacuum")

    claimed = {}
    for a, b, c, multiplicity in doc["N"]:
        if a not in labels or b not in labels or c not in labels:
            raise ValueError("realization fusion row contains an unknown label")
        key = (a, b, c)
        if key in claimed:
            raise ValueError("realization fusion tensor contains a duplicate row")
        claimed[key] = int(multiplicity)

    family = doc["construction"]["family"]
    if family == "drinfeld_double_rep":
        canonical = REP.double_s3_fusion()
        parent_simples = _SIMPLES
        construction = "Rep(D(S3)) fusion subcategory"
        parent_checks = {
            "parent_module_axioms": True,
            "parent_dimension_census": True,
        }
    elif family == "finite_group_rep":
        canonical = REP.dihedral_fusion(11)
        parent_simples = _D11_SIMPLES
        construction = (
            "Rep(D_11), D_11=<r,s | r^11=s^2=1, srs=r^-1>, order 22"
        )
        parent_checks = {
            "parent_group_presentation": True,
            "parent_representation_homomorphisms": True,
            "parent_character_orthogonality": True,
            "parent_dimension_census": True,
        }
    else:
        raise ValueError("unsupported constructive realization family")
    inverse_map = {simple: label for label, simple in simple_map.items()}
    selected_simples = set(inverse_map)
    for simple in selected_simples:
        duals = [
            candidate for candidate in parent_simples
            if canonical[(simple, candidate, "A")]
        ]
        if len(duals) != 1 or duals[0] not in selected_simples:
            raise ValueError(
                "selected Drinfeld-double simples are not dual closed")
    for a in labels:
        for b in labels:
            for parent_simple in parent_simples:
                multiplicity = canonical[
                    (simple_map[a], simple_map[b], parent_simple)
                ]
                if multiplicity and parent_simple not in inverse_map:
                    raise ValueError(
                        "selected Drinfeld-double simples are not tensor closed"
                    )
            for c in labels:
                expected = canonical[(simple_map[a], simple_map[b], simple_map[c])]
                if claimed.get((a, b, c), 0) != expected:
                    raise ValueError(
                        "realization fusion tensor differs at %s*%s -> %s"
                        % (a, b, c)
                    )

    checks = {
        "schema": True,
        "canonical_parent_recomputed": True,
        "simple_map_bijective": True,
        "tensor_unit": True,
        "dual_closed": True,
        "tensor_closed": True,
        "fusion_tensor_exact": True,
    }
    checks.update(parent_checks)
    return {
        "outcome": "PROVED",
        "profile": "fusion_category@v1",
        "construction": construction,
        "rank": len(labels),
        "checks": checks,
    }


def r6_015_document(kb_object_path):
    """Build the R6_015 realization fixture from the immutable KB payload."""
    entry = json.load(open(kb_object_path))
    if (entry.get("id") != "NOCAT:R6_015" or
            entry.get("classification", {}).get("type") !=
            "no_categorification"):
        raise ValueError("input is not the historical R6_015 NOCAT object")
    obj = entry["payload"]["object"]
    payload = {"object_schema": "umtc-v1", "object": obj}
    payload_sha = hashlib.sha256(
        json.dumps(payload, sort_keys=True).encode()).hexdigest()
    if payload_sha != entry.get("payload_sha256"):
        raise ValueError("historical R6_015 payload hash is inconsistent")
    doc = {
        "schema": db_schema.FUSION_CATEGORY_REALIZATION_V1,
        "ring": "R6_015",
        "labels": obj["labels"],
        "unit": obj["unit"],
        "N": obj["N"],
        "multiplicity_free": True,
        "construction": {
            "family": "drinfeld_double_rep",
            "group": "S3",
            "simple_map": dict(_R6_015_SIMPLE_MAP),
        },
    }
    verify_realization(doc)
    return doc


def r7_016_document(kb_object_path):
    """Build the R7_016 Rep(D_11) fixture from the immutable KB payload."""
    entry = json.load(open(kb_object_path))
    if (entry.get("id") != "NOCAT:R7_016" or
            entry.get("classification", {}).get("type") !=
            "no_categorification"):
        raise ValueError("input is not the historical R7_016 NOCAT object")
    obj = entry["payload"]["object"]
    payload = {"object_schema": "umtc-v1", "object": obj}
    payload_sha = hashlib.sha256(
        json.dumps(payload, sort_keys=True).encode()).hexdigest()
    if payload_sha != entry.get("payload_sha256"):
        raise ValueError("historical R7_016 payload hash is inconsistent")
    doc = {
        "schema": db_schema.FUSION_CATEGORY_REALIZATION_V1,
        "ring": "R7_016",
        "labels": obj["labels"],
        "unit": obj["unit"],
        "N": obj["N"],
        "multiplicity_free": True,
        "construction": {
            "family": "finite_group_rep",
            "group": "D11_order22",
            "presentation": "r^11=s^2=1; srs=r^-1",
            "simple_map": dict(_R7_016_SIMPLE_MAP),
        },
    }
    verify_realization(doc)
    return doc


def _render_realization_fixture(doc):
    """Stable human-readable bytes for the committed constructive fixture."""
    lines = [
        "{",
        '  "schema": %s,' % json.dumps(doc["schema"]),
        '  "ring": %s,' % json.dumps(doc["ring"]),
        '  "labels": [',
    ]
    for i, label in enumerate(doc["labels"]):
        suffix = "," if i + 1 < len(doc["labels"]) else ""
        lines.append("    %s%s" % (json.dumps(label), suffix))
    lines.extend([
        "  ],",
        '  "unit": %s,' % json.dumps(doc["unit"]),
        '  "N": [',
    ])
    for i, row in enumerate(doc["N"]):
        suffix = "," if i + 1 < len(doc["N"]) else ""
        lines.append("    %s%s" % (json.dumps(row), suffix))
    simple_map = doc["construction"]["simple_map"]
    lines.extend([
        "  ],",
        '  "multiplicity_free": true,',
        '  "construction": {',
        '    "family": "drinfeld_double_rep",',
        '    "group": "S3",',
        '    "simple_map": {',
    ])
    items = list(simple_map.items())
    for i, (label, simple) in enumerate(items):
        suffix = "," if i + 1 < len(items) else ""
        lines.append(
            "      %s: %s%s" %
            (json.dumps(label), json.dumps(simple), suffix))
    lines.extend([
        "    }",
        "  }",
        "}",
        "",
    ])
    return "\n".join(lines)


def write_r6_015_fixture(kb_object_path, output_path):
    """Committed writer for the exact R6_015 constructive evidence."""
    doc = r6_015_document(kb_object_path)
    rendered = _render_realization_fixture(doc)
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    with open(output_path, "w") as fh:
        fh.write(rendered)
    return doc


def main():
    import argparse

    parser = argparse.ArgumentParser(
        description="verify or generate an exact fusion-category realization"
    )
    parser.add_argument("path", nargs="?")
    parser.add_argument(
        "--write-r6-015", metavar="OUTPUT",
        help="generate the R6_015 constructive fixture at OUTPUT")
    parser.add_argument(
        "--kb-object",
        default=os.path.join(
            os.path.dirname(__file__), "..", "kb", "objects",
            "NOCAT__R6_015.json"))
    args = parser.parse_args()
    if args.write_r6_015:
        write_r6_015_fixture(args.kb_object, args.write_r6_015)
        print(json.dumps(verify_realization(args.write_r6_015), sort_keys=True))
    elif args.path:
        print(json.dumps(verify_realization(args.path), sort_keys=True))
    else:
        parser.error("provide a fixture path or --write-r6-015 OUTPUT")


if __name__ == "__main__":
    main()
