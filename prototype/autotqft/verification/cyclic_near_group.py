"""Complete near-group fusion structure from supplied mathematical coordinates."""

from copy import deepcopy
from math import prod

from autotqft.evidence import category_contract as CONTRACT


def check_cyclic_fusion_structure(labels, unit, rows, data, noninvertible_label):
    """Check every N coefficient for supplied cyclic factors of an n'=n group.

    Coordinates are supplied, not inferred from object names or a family tag.
    This cheap N-only check is independent of F, basis, arithmetic and the
    constructor. On a verified fusion category it identifies its invertible
    objects, not a microscopic symmetry, grading or tensor-category action.
    """
    if (type(labels) is not list or
            any(type(a) is not str or not a for a in labels) or
            len(set(labels)) != len(labels) or unit not in labels or
            type(noninvertible_label) is not str or noninvertible_label == unit or
            type(data) is not dict or set(data) != {"cyclic_orders", "label_coordinates"}):
        raise ValueError("cyclic fusion structure needs explicit labels and coordinates")
    orders, coordinates = data["cyclic_orders"], data["label_coordinates"]
    if (type(orders) is not list or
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
    observed = CONTRACT.fusion_coefficients(labels, rows)
    if observed != expected:
        raise ValueError("complete N differs from the cyclic near-group rule")
    cyclic = len(orders) <= 1
    return dict(predicate="complete_N_equals_cyclic_near_group_n_equals_order" if cyclic else
            "complete_N_equals_abelian_near_group_n_equals_order",
        status="passed", data=deepcopy(data),
        noninvertible_label=rho, noninvertible_self_multiplicity=n,
        checked_products=(n + 1) ** 2, checked_nonzero_rows=len(expected),
        scope=("Complete N only: cyclic invertible objects and one noninvertible object; " if cyclic else
               "Complete N only: finite abelian invertible objects and one noninvertible object; ") +
              "no F/R, grading, tensor action, metric or microscopic symmetry claim.")
