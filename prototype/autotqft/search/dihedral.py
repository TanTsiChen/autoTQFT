"""Bounded Rep(D_n) proposals using the existing complete exact constructor.

n is the rotation order; the group has order 2n. The ten admitted integers
3..12 define a development search window, not all finite groups or a category
census. The output has symmetric braiding; no modular or physical TQFT claim
follows. Ordinary full N/F/R verification and identity remain separate.
"""

from __future__ import annotations

import hashlib
from pathlib import Path

from autotqft.completion import representations as REP
from autotqft.evidence import exact_json as CI, reference as REFERENCE

FAMILY = "dihedral-representation-rotation-orders-3-through-12@v1"
CONSTRUCTOR_ROUTE = "exact-dihedral-representation-constructor@v1"
PARAMETER_SCHEMA = "symmetry-dihedral-representation-parameter@v1-candidate"
STRATUM_SCHEMA = "symmetry-dihedral-representation-stratum@v1-candidate"
RULESET_SCHEMA = "symmetry-dihedral-representation-ruleset@v1-candidate"
CONSTRUCTION_SCHEMA = "symmetry-dihedral-representation-construction@v1-candidate"
ROTATION_ORDERS = tuple(range(3, 13))
_REPO = Path(__file__).resolve().parents[3]


def _document(kind, body):
    schema = "symmetry-dihedral-representation-" + kind + "@v1-candidate"
    digest = hashlib.sha256(CI.canonical_bytes([schema, body])).hexdigest()
    return {"schema": schema,
            kind + "_id": "symmetry-dihedral-representation-" + kind + "-sha256-" + digest,
            "body": body}


def _reference(document, kind):
    raw = CI.canonical_bytes(document)
    return REFERENCE.build(document[kind + "_id"], document["schema"], raw), raw


def stratum_document():
    return _document("stratum", {
        "family": FAMILY, "constructor_route": CONSTRUCTOR_ROUTE,
        "parameter_points": [{"ordinal": i, "rotation_order": n, "group_order": 2*n}
                             for i, n in enumerate(ROTATION_ORDERS, 1)],
        "parameter_count": len(ROTATION_ORDERS),
        "selection_scope": "ten selected rotation orders, not distinct-category or finite-group coverage",
        "output_scope": "complete symmetric braided N/F/R; not modular or a physical symmetry action",
        "scientific_verdict": "NONE",
    })


def build_parameter(rotation_order):
    if type(rotation_order) is not int or rotation_order not in ROTATION_ORDERS:
        raise ValueError("rotation_order must be one of the declared integers 3 through 12")
    return _document("parameter", {
        "family": FAMILY, "stratum_id": stratum_document()["stratum_id"],
        "rotation_order": rotation_order,
        "point_ordinal": ROTATION_ORDERS.index(rotation_order) + 1,
        "requested_output": "complete-exact-nfr-presentation@v1",
        "scientific_verdict": "NONE",
    })


def validate_parameter(document):
    try:
        expected = build_parameter(document["body"]["rotation_order"])
        if CI.canonical_bytes(document) != CI.canonical_bytes(expected):
            raise ValueError("dihedral parameter differs from its exact proposal contract")
        return expected
    except (KeyError, TypeError) as exc:
        raise ValueError("invalid dihedral representation parameter") from exc


def all_parameters():
    return tuple(build_parameter(n) for n in ROTATION_ORDERS)


def parameter_reference(parameter):
    return _reference(validate_parameter(parameter), "parameter")


def stratum_reference():
    return _reference(stratum_document(), "stratum")


def ruleset_reference():
    components = []
    for relative in (
            "prototype/autotqft/search/dihedral.py",
            "prototype/autotqft/completion/representations.py",
            "prototype/autotqft/backends/exact_algebraic.py",
            "prototype/autotqft/verification/scalar_spec.py"):
        raw = (_REPO / relative).read_bytes()
        component = REFERENCE.build(
            "dihedral-source-sha256-" + hashlib.sha256(raw).hexdigest(),
            "python-source@v1", raw, media_type="text/plain")
        components.append({"logical_name": relative, "artifact": component})
    return _reference(_document("ruleset", {
        "family": FAMILY, "constructor_route": CONSTRUCTOR_ROUTE,
        "parameter_schema": PARAMETER_SCHEMA,
        "rule": "complete rational rotation-charge/reflection intertwiner bases in the retained row-major gauge",
        "scope": "one unverified complete symmetric braided presentation; no census or modular claim",
        "components": components, "scientific_verdict": "NONE",
    }), "ruleset")


def construct(parameter):
    parameter = validate_parameter(parameter)
    n = parameter["body"]["rotation_order"]
    spec = REP.dihedral(n)
    return _document("construction", {
        "authority": "deterministic_complete_coordinate_materialization_no_verdict",
        "parameter": parameter_reference(parameter)[0], "stratum": stratum_reference()[0],
        "ruleset": ruleset_reference()[0], "constructor_route": CONSTRUCTOR_ROUTE,
        "structural_checks": {"rotation_order": n, "group_order": 2*n,
                              "rank": len(spec["labels"]), "symmetric_braiding": True},
        "spec": spec, "coordinate_closure": "complete-exact-nfr-materialized-unverified",
        "scientific_verdict": "NONE",
    })
