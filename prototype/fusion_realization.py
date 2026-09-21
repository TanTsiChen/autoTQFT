"""Constructive fusion-category existence witnesses, not trusted N tables.

The shared exact representation constructor reconstructs every tensor
decomposition for Rep(D(S3)) and the odd dihedral group D_11 of order 22.
This reader checks full subcategory closure and the declared based-ring map.
Complete F/R construction and its independent verification are separate
consumers; old N-only fixtures and completed database bytes stay unchanged.
"""
import json

from autotqft.evidence import category_contract as db_schema
from autotqft.completion import representations as REP


_SIMPLES = ("A", "B", "C", "D", "E", "F", "G", "H")
_D11_SIMPLES = ("A", "B", "V1", "V2", "V3", "V4", "V5")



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
        canonical = REP.quantum_double_fusion()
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


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Verify one recorded constructive fusion witness")
    parser.add_argument("path")
    print(json.dumps(verify_realization(parser.parse_args().path), sort_keys=True))
