"""Complete near-group fusion structure and qualified source-proof consumption."""

from math import prod

from autotqft.evidence import exact_json as CI, reference as REFERENCE
from autotqft.verification import closed_object as CLOSED


def check_cyclic_fusion_structure(spec_raw, subject, data, noninvertible_label):
    """Check every N coefficient for supplied cyclic factors of an n'=n group.

    Coordinates are supplied, not inferred from object names or a family tag.
    This cheap N-only check is independent of F, basis, arithmetic and the
    constructor. On a verified fusion category it identifies its invertible
    objects, not a microscopic symmetry, grading or tensor-category action.
    """
    REFERENCE.validate(subject)
    if (subject["artifact_schema"] != "spec@v3" or
            REFERENCE.build(subject["artifact_id"], "spec@v3", spec_raw) != subject):
        raise ValueError("cyclic fusion structure has the wrong subject")
    spec = CI.loads_canonical_document(spec_raw)
    labels, unit, rows = spec["labels"], spec["unit"], spec["N"]
    if (spec["schema"] != "spec@v3" or type(labels) is not list or
            any(type(a) is not str or not a for a in labels) or
            len(set(labels)) != len(labels) or unit not in labels or
            type(noninvertible_label) is not str or noninvertible_label == unit or
            type(data) is not dict or set(data) != {"cyclic_orders", "label_coordinates"}):
        raise ValueError("cyclic fusion structure needs explicit labels and coordinates")
    orders, coordinates = data["cyclic_orders"], data["label_coordinates"]
    if (type(orders) is not list or not orders or
            any(type(q) is not int or q < (1 if len(orders) == 1 else 2) for q in orders) or
            type(coordinates) is not dict):
        raise ValueError("cyclic group order is invalid")
    n = prod(orders)
    if (len(coordinates) != n or noninvertible_label in coordinates or
            set(coordinates) | {noninvertible_label} != set(labels) or
            coordinates.get(unit) != [0] * len(orders)):
        raise ValueError("cyclic group does not have the claimed fusion-label domain")
    for coordinate in coordinates.values():
        if (type(coordinate) is not list or len(coordinate) != len(orders) or
                any(type(x) is not int or not 0 <= x < q for x, q in zip(coordinate, orders))):
            raise ValueError("cyclic coordinate is outside its exact range")
    by_coordinate = {tuple(value): label for label, value in coordinates.items()}
    if len(by_coordinate) != n:
        raise ValueError("cyclic coordinates are not bijective")
    rho = noninvertible_label
    expected = {(a, b, by_coordinate[tuple((u + v) % q for u, v, q in zip(x, y, orders))]): 1
                for a, x in coordinates.items() for b, y in coordinates.items()}
    for a in coordinates:
        expected.update({(a, rho, rho): 1, (rho, a, rho): 1, (rho, rho, a): 1})
    expected[rho, rho, rho] = n
    if type(rows) is not list or len(rows) != len(expected):
        raise ValueError("cyclic fusion rule has missing or extra nonzero rows")
    observed = {}
    for row in rows:
        if (type(row) is not list or len(row) != 4 or
                any(type(a) is not str or a not in labels for a in row[:3]) or
                type(row[3]) is not int or row[3] < 1 or tuple(row[:3]) in observed):
            raise ValueError("cyclic fusion row is invalid or repeated")
        observed[tuple(row[:3])] = row[3]
    if observed != expected:
        raise ValueError("complete N differs from the cyclic near-group rule")
    cyclic = len(orders) == 1
    return dict(predicate="complete_N_equals_cyclic_near_group_n_equals_order" if cyclic else
            "complete_N_equals_abelian_near_group_n_equals_order",
        status="passed", subject=CI.copy_exact(subject), data=CI.copy_exact(data),
        noninvertible_label=rho, noninvertible_self_multiplicity=n,
        checked_products=(n + 1) ** 2, checked_nonzero_rows=len(expected),
        scope=("Complete N only: cyclic invertible objects and one noninvertible object; " if cyclic else
               "Complete N only: finite abelian invertible objects and one noninvertible object; ") +
              "no F/R, grading, tensor action, metric or microscopic symmetry claim.")


def source_theorem_parent(execution):
    """Read the qualified source/F theorem bound to a complete positive parent.

    The canonical proof checks all source premises and every normal-gauge F
    coefficient. Its orthonormal construction supplies the C*-structure needed
    by Corollary 5; an arbitrary positive pentagon proof does not. No saved
    generation flag, second source, fresh reconstruction or metric replay is
    needed. Original evidence is resolved by its owner without new algebra.
    """
    receipt, _, _, _, parent_raw = CLOSED.validate_fusion_parent(execution)
    sources = [ref for ref in receipt["body"]["execution_trace"][0]["evidence_artifacts"]
               if ref["artifact_schema"] in CLOSED.NEAR_GROUP_SOURCE_SCHEMAS]
    if len(sources) != 1 or CI.loads_canonical_document(parent_raw)["indexing"] != "multiplicity@v2":
        raise ValueError("source partition requires a complete normal-gauge source-theorem proof")
    return CI.loads_canonical_document(execution.artifact_bytes(sources[0]["artifact_id"]))
