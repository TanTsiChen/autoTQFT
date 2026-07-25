"""Exact constructive fusion-ring realizations used as positive evidence.

The first released construction is a fusion subcategory of Rep(D(S3)).  Its
fusion coefficients are not trusted fixture data: this module reconstructs all
eight irreducible Yetter-Drinfeld modules over S3, computes their exact
Drinfeld-double characters over Q(omega), decomposes every tensor character,
and then checks closure and the claimed based-ring isomorphism.

The mathematical existence input is constructive and standard: finite
dimensional representations of the semisimple Hopf algebra D(S3) form a fusion
category, and a full tensor-closed set of simple objects is a fusion
subcategory.
"""
import functools
import hashlib
import itertools
import json
import os
from fractions import Fraction

import db_schema


def _q(a=0, b=0):
    """a + b*omega in Q[omega]/(omega^2 + omega + 1)."""
    return (Fraction(a), Fraction(b))


_ZERO = _q()
_ONE = _q(1)


def _add(x, y):
    return (x[0] + y[0], x[1] + y[1])


def _neg(x):
    return (-x[0], -x[1])


def _sub(x, y):
    return _add(x, _neg(y))


def _mul(x, y):
    a, b = x
    c, d = y
    return (a * c - b * d, a * d + b * c - b * d)


def _inv(x):
    a, b = x
    norm = a * a - a * b + b * b
    if not norm:
        raise ZeroDivisionError("zero in Q(omega)")
    return ((a - b) / norm, -b / norm)


def _div(x, y):
    return _mul(x, _inv(y))


def _sum(values):
    total = _ZERO
    for value in values:
        total = _add(total, value)
    return total


def _omega(power):
    return (_ONE, _q(0, 1), _q(-1, -1))[power % 3]


_S3 = tuple(itertools.permutations(range(3)))
_IDENTITY = (0, 1, 2)
_TRANSPOSE = (1, 0, 2)
_THREE_CYCLE = (1, 2, 0)
_SIMPLES = ("A", "B", "C", "D", "E", "F", "G", "H")
_R6_015_SIMPLE_MAP = {
    "1": "A",
    "2": "B",
    "3": "C",
    "4": "F",
    "5": "G",
    "6": "H",
}


def _compose(left, right):
    return tuple(left[right[i]] for i in range(3))


def _inverse(p):
    out = [0] * 3
    for i, image in enumerate(p):
        out[image] = i
    return tuple(out)


def _conjugate(x, g):
    return _compose(_compose(x, g), _inverse(x))


def _sign(p):
    inversions = sum(p[i] > p[j] for i in range(3) for j in range(i + 1, 3))
    return -1 if inversions % 2 else 1


def _centralizer(g):
    return tuple(x for x in _S3 if _compose(x, g) == _compose(g, x))


def _left_coset_representatives(subgroup):
    unseen = set(_S3)
    reps = []
    while unseen:
        representative = min(unseen)
        coset = {_compose(representative, h) for h in subgroup}
        reps.append(representative)
        unseen.difference_update(coset)
    return tuple(reps)


def _standard_matrix(p):
    # Basis v1=e0-e2, v2=e1-e2 of the sum-zero permutation module.
    basis = ((1, 0, -1), (0, 1, -1))
    matrix = [[_ZERO for _ in range(2)] for _ in range(2)]
    for column, vector in enumerate(basis):
        image = [0, 0, 0]
        for i, coefficient in enumerate(vector):
            image[p[i]] += coefficient
        matrix[0][column] = _q(image[0])
        matrix[1][column] = _q(image[1])
    return matrix


def _matmul(left, right):
    nrows = len(left)
    inner = len(right)
    ncols = len(right[0])
    return [
        [
            _sum(_mul(left[i][k], right[k][j]) for k in range(inner))
            for j in range(ncols)
        ]
        for i in range(nrows)
    ]


def _induced_module(representative, character):
    subgroup = _centralizer(representative)
    reps = _left_coset_representatives(subgroup)
    grades = tuple(_conjugate(t, representative) for t in reps)
    actions = {}
    for x in _S3:
        matrix = [[_ZERO for _ in reps] for _ in reps]
        for column, t in enumerate(reps):
            xt = _compose(x, t)
            found = None
            for row, target in enumerate(reps):
                for h in subgroup:
                    if xt == _compose(target, h):
                        found = (row, h)
                        break
                if found is not None:
                    break
            if found is None:
                raise AssertionError("left-coset action did not close")
            row, h = found
            matrix[row][column] = character(h)
        actions[x] = matrix
    return {"grades": grades, "actions": actions}


def _identity_module(kind):
    if kind == "C":
        return {
            "grades": (_IDENTITY, _IDENTITY),
            "actions": {x: _standard_matrix(x) for x in _S3},
        }
    character = (
        (lambda _x: _ONE) if kind == "A"
        else (lambda x: _q(_sign(x)))
    )
    return _induced_module(_IDENTITY, character)


def _cyclic_exponent(x):
    value = _IDENTITY
    for exponent in range(3):
        if value == x:
            return exponent
        value = _compose(value, _THREE_CYCLE)
    raise ValueError("element is outside the chosen C3 centralizer")


@functools.lru_cache(maxsize=1)
def _modules():
    transposition_characters = {
        "D": lambda _x: _ONE,
        "E": lambda x: _q(1 if x == _IDENTITY else -1),
    }
    cycle_characters = {
        "F": lambda _x: _ONE,
        "G": lambda x: _omega(_cyclic_exponent(x)),
        "H": lambda x: _omega(2 * _cyclic_exponent(x)),
    }
    out = {name: _identity_module(name) for name in ("A", "B", "C")}
    out.update({
        name: _induced_module(_TRANSPOSE, character)
        for name, character in transposition_characters.items()
    })
    out.update({
        name: _induced_module(_THREE_CYCLE, character)
        for name, character in cycle_characters.items()
    })
    expected_dimensions = {
        "A": 1, "B": 1, "C": 2, "D": 3,
        "E": 3, "F": 2, "G": 2, "H": 2,
    }
    if ({name: len(module["grades"]) for name, module in out.items()} !=
            expected_dimensions or
            sum(dimension * dimension
                for dimension in expected_dimensions.values()) != 36):
        raise AssertionError("D(S3) simple-module dimension census failed")
    for name, module in out.items():
        dimension = expected_dimensions[name]
        identity_matrix = [
            [_ONE if i == j else _ZERO for j in range(dimension)]
            for i in range(dimension)
        ]
        if module["actions"][_IDENTITY] != identity_matrix:
            raise AssertionError("D(S3) module identity action failed")
        for x in _S3:
            matrix = module["actions"][x]
            for row in range(dimension):
                for column in range(dimension):
                    if (matrix[row][column] != _ZERO and
                            module["grades"][row] !=
                            _conjugate(x, module["grades"][column])):
                        raise AssertionError(
                            "D(S3) Yetter-Drinfeld grading compatibility failed")
            for y in _S3:
                if (_matmul(matrix, module["actions"][y]) !=
                        module["actions"][_compose(x, y)]):
                    raise AssertionError(
                        "D(S3) module group action failed")
    return out


def _character(module):
    out = {}
    for grade in _S3:
        for x in _S3:
            matrix = module["actions"][x]
            trace = _ZERO
            for i, basis_grade in enumerate(module["grades"]):
                if basis_grade == grade:
                    trace = _add(trace, matrix[i][i])
            out[(grade, x)] = trace
    return out


def _rank(rows):
    work = [list(row) for row in rows]
    if not work:
        return 0
    ncols = len(work[0])
    pivot_row = 0
    for column in range(ncols):
        pivot = next(
            (i for i in range(pivot_row, len(work))
             if work[i][column] != _ZERO),
            None,
        )
        if pivot is None:
            continue
        work[pivot_row], work[pivot] = work[pivot], work[pivot_row]
        scale = _inv(work[pivot_row][column])
        work[pivot_row] = [_mul(scale, value) for value in work[pivot_row]]
        for i in range(len(work)):
            if i == pivot_row or work[i][column] == _ZERO:
                continue
            factor = work[i][column]
            work[i] = [
                _sub(value, _mul(factor, pivot_value))
                for value, pivot_value in zip(work[i], work[pivot_row])
            ]
        pivot_row += 1
        if pivot_row == len(work):
            break
    return pivot_row


def _solve_square(matrix, target):
    n = len(matrix)
    work = [list(row) + [value] for row, value in zip(matrix, target)]
    for column in range(n):
        pivot = next(
            (i for i in range(column, n) if work[i][column] != _ZERO),
            None,
        )
        if pivot is None:
            raise ValueError("singular exact character matrix")
        work[column], work[pivot] = work[pivot], work[column]
        scale = _inv(work[column][column])
        work[column] = [_mul(scale, value) for value in work[column]]
        for i in range(n):
            if i == column or work[i][column] == _ZERO:
                continue
            factor = work[i][column]
            work[i] = [
                _sub(value, _mul(factor, pivot_value))
                for value, pivot_value in zip(work[i], work[column])
            ]
    return [work[i][-1] for i in range(n)]


@functools.lru_cache(maxsize=1)
def drinfeld_double_s3_fusion():
    """Return every exact fusion coefficient N[a,b,c] for Rep(D(S3))."""
    characters = {name: _character(module) for name, module in _modules().items()}
    evaluation_points = tuple((g, x) for g in _S3 for x in _S3)
    rows = [
        [characters[name][point] for name in _SIMPLES]
        for point in evaluation_points
    ]
    selected = []
    selected_rows = []
    for i, row in enumerate(rows):
        if _rank(selected_rows + [row]) > len(selected_rows):
            selected.append(i)
            selected_rows.append(row)
        if len(selected_rows) == len(_SIMPLES):
            break
    if len(selected_rows) != len(_SIMPLES):
        raise AssertionError("D(S3) irreducible characters are not independent")

    product_pairs = {
        g: tuple(
            (left, right) for left in _S3 for right in _S3
            if _compose(left, right) == g
        )
        for g in _S3
    }
    fusion = {}
    for left_name in _SIMPLES:
        for right_name in _SIMPLES:
            tensor_character = []
            for g, x in evaluation_points:
                value = _ZERO
                for left_grade, right_grade in product_pairs[g]:
                    value = _add(
                        value,
                        _mul(
                            characters[left_name][(left_grade, x)],
                            characters[right_name][(right_grade, x)],
                        ),
                    )
                tensor_character.append(value)
            coefficients = _solve_square(
                selected_rows,
                [tensor_character[i] for i in selected],
            )
            reconstructed = [
                _sum(
                    (_mul(row[j], coefficients[j])
                     for j in range(len(_SIMPLES)))
                )
                for row in rows
            ]
            if reconstructed != tensor_character:
                raise AssertionError("D(S3) tensor character did not decompose")
            for simple, coefficient in zip(_SIMPLES, coefficients):
                if coefficient[1] or coefficient[0].denominator != 1:
                    raise AssertionError("D(S3) fusion multiplicity is not integral")
                multiplicity = int(coefficient[0])
                if multiplicity < 0:
                    raise AssertionError("D(S3) fusion multiplicity is negative")
                fusion[(left_name, right_name, simple)] = multiplicity
    return fusion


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

    canonical = drinfeld_double_s3_fusion()
    inverse_map = {simple: label for label, simple in simple_map.items()}
    selected_simples = set(inverse_map)
    for simple in selected_simples:
        duals = [
            candidate for candidate in _SIMPLES
            if canonical[(simple, candidate, "A")]
        ]
        if len(duals) != 1 or duals[0] not in selected_simples:
            raise ValueError(
                "selected Drinfeld-double simples are not dual closed")
    for a in labels:
        for b in labels:
            for parent_simple in _SIMPLES:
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

    return {
        "outcome": "PROVED",
        "profile": "fusion_category@v1",
        "construction": "Rep(D(S3)) fusion subcategory",
        "rank": len(labels),
        "checks": {
            "schema": True,
            "parent_module_axioms": True,
            "parent_dimension_census": True,
            "canonical_parent_recomputed": True,
            "simple_map_bijective": True,
            "tensor_unit": True,
            "dual_closed": True,
            "tensor_closed": True,
            "fusion_tensor_exact": True,
        },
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
