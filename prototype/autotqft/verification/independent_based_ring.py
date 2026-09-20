"""Independent dense replay of the based-ring proposition for complete N coordinates.

This module deliberately does not import the ordinary ``verify_based_ring``
checker or the N artifact decoder.  It checks the same exact mathematical
proposition from a complete dense logical presentation by left-regular fusion
matrices.  It has no identity, admission, writer, or product authority.
"""


SCHEMA = "atlas-n-independent-based-ring-replay@v1"
CHECKER = "independent-dense-left-regular-based-ring-replay@v1"


def _result(outcome, predicate, witness):
    return {
        "schema": SCHEMA,
        "checker": CHECKER,
        "outcome": outcome,
        "predicate": predicate,
        "witness": witness,
    }


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def replay(logical_payload):
    """Return PROVED or DISPROVED for one complete logical N presentation."""
    required = {
        "schema", "artifact_profile", "basis_labels", "unit_label",
        "dual_labels", "coordinate_order", "fusion_convention",
        "value_language", "coefficients",
    }
    if (
            not isinstance(logical_payload, dict) or
            set(logical_payload) != required or
            logical_payload.get("schema") !=
                "atlas-n-logical-coordinate-presentation@v2" or
            logical_payload.get("artifact_profile") != "n_coordinates" or
            logical_payload.get("coordinate_order") !=
                "basis-label-order-a-major-b-middle-c-minor@v1" or
            logical_payload.get("fusion_convention") !=
                "N_ab^c=dim_Hom(c,a_tensor_b)@v1" or
            logical_payload.get("value_language") !=
                "nonnegative-arbitrary-precision-integers@v1"):
        raise ValueError("independent N replay received the wrong profile")

    labels = logical_payload["basis_labels"]
    unit = logical_payload["unit_label"]
    dual_labels = logical_payload["dual_labels"]
    coefficients = logical_payload["coefficients"]
    if (
            not isinstance(labels, list) or not labels or
            any(not isinstance(label, str) or not label for label in labels) or
            len(set(labels)) != len(labels) or
            unit not in labels or
            not isinstance(dual_labels, list) or
            len(dual_labels) != len(labels) or
            any(label not in labels for label in dual_labels) or
            not isinstance(coefficients, list) or
            len(coefficients) != len(labels) ** 3 or
            any(not _is_int(value) or value < 0 for value in coefficients)):
        raise ValueError("independent N replay received incomplete coordinates")

    rank = len(labels)
    positions = {label: index for index, label in enumerate(labels)}
    unit_index = positions[unit]
    dual = [positions[label] for label in dual_labels]

    def n(a, b, c):
        return coefficients[(a * rank + b) * rank + c]

    for a in range(rank):
        for c in range(rank):
            wanted = 1 if a == c else 0
            if n(unit_index, a, c) != wanted:
                return _result(
                    "DISPROVED", "left_unit",
                    {"a": a, "c": c, "actual": n(unit_index, a, c),
                     "expected": wanted})
            if n(a, unit_index, c) != wanted:
                return _result(
                    "DISPROVED", "right_unit",
                    {"a": a, "c": c, "actual": n(a, unit_index, c),
                     "expected": wanted})

    if dual[unit_index] != unit_index:
        return _result(
            "DISPROVED", "dual_unit",
            {"actual": dual[unit_index], "expected": unit_index})
    for a in range(rank):
        if dual[dual[a]] != a:
            return _result(
                "DISPROVED", "dual_involution",
                {"a": a, "dual_dual_a": dual[dual[a]]})

    for a in range(rank):
        for b in range(rank):
            wanted = 1 if b == dual[a] else 0
            if n(a, b, unit_index) != wanted:
                return _result(
                    "DISPROVED", "simple_unit_pairing",
                    {"a": a, "b": b,
                     "actual": n(a, b, unit_index), "expected": wanted})

    # Left-regular formulation: L_a L_b = sum_c N[a,b,c] L_c.
    # Matrix row is output, column is the right multiplication input.
    matrices = [
        [[n(a, b, c) for b in range(rank)] for c in range(rank)]
        for a in range(rank)
    ]
    for a in range(rank):
        for b in range(rank):
            for row in range(rank):
                for column in range(rank):
                    lhs = sum(
                        matrices[a][row][middle] *
                        matrices[b][middle][column]
                        for middle in range(rank))
                    rhs = sum(
                        n(a, b, c) * matrices[c][row][column]
                        for c in range(rank))
                    if lhs != rhs:
                        return _result(
                            "DISPROVED", "associativity_left_regular",
                            {"a": a, "b": b, "row": row,
                             "column": column, "lhs": lhs, "rhs": rhs})

    for a in range(rank):
        for b in range(rank):
            for c in range(rank):
                value = n(a, b, c)
                if value != n(dual[b], dual[a], dual[c]):
                    return _result(
                        "DISPROVED", "dual_anti_involution",
                        {"a": a, "b": b, "c": c, "actual": value,
                         "dual_value": n(dual[b], dual[a], dual[c])})
                if value != n(dual[a], c, b):
                    return _result(
                        "DISPROVED", "frobenius_left",
                        {"a": a, "b": b, "c": c, "actual": value,
                         "reciprocal": n(dual[a], c, b)})
                if value != n(c, dual[b], a):
                    return _result(
                        "DISPROVED", "frobenius_right",
                        {"a": a, "b": b, "c": c, "actual": value,
                         "reciprocal": n(c, dual[b], a)})

    return _result("PROVED", None, {})
