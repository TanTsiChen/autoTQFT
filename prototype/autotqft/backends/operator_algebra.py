"""Finite tensor-operator expansion, relations and real linear solving.

The caller supplies exact scalar parsing. There is no lattice, target, model
family, solver policy or phase decision in this kernel. Local Hermitian matrix
bases are derived from dimensions, with explicit parity lifts for odd actions.
Relations are evaluated without constructing the many-body Hilbert matrix.
"""

from collections import defaultdict
from functools import lru_cache
from itertools import product

import sympy as sp
from sympy.polys.numberfields import to_number_field
from sympy.polys.polyerrors import NotAlgebraic
from sympy.solvers.solveset import NonlinearError


class BudgetExceeded(ValueError):
    """The declared operation budget was exhausted; no negative follows."""


class Unresolved(ValueError):
    """Exact scalar equality is unresolved."""


@lru_cache(maxsize=8192)
def reduced(value):
    value = sp.simplify(sp.expand(value))
    if not value.free_symbols and value.is_zero is None:
        # SymPy's assumptions can leave even a root-of-unity sum undecided.
        # Use its general exact algebraic-number representation, with no
        # prescribed number field or floating-point zero tolerance.
        try:
            if to_number_field(value).rep.is_zero:
                return sp.Integer(0)
        except (NotAlgebraic, NotImplementedError) as exc:
            raise Unresolved("Exact scalar zero test did not decide.") from exc
    return value


def exact_zero(value):
    """The same scalar decision for elimination pivots and operator residuals."""
    return reduced(value) == 0


def clean(terms):
    return {word: value for word, raw in terms.items() if (value := reduced(raw)) != 0}


@lru_cache(maxsize=16)
def local_basis(dimension):
    """An orthogonal Hermitian basis including identity; matrices define IDs."""
    values = [sp.ImmutableMatrix(sp.eye(dimension))]
    for a in range(dimension):
        for b in range(a + 1, dimension):
            symmetric, antisymmetric = sp.zeros(dimension), sp.zeros(dimension)
            symmetric[a, b] = symmetric[b, a] = 1
            antisymmetric[a, b], antisymmetric[b, a] = -sp.I, sp.I
            values.extend((sp.ImmutableMatrix(symmetric), sp.ImmutableMatrix(antisymmetric)))
    for k in range(1, dimension):
        values.append(sp.ImmutableMatrix(sp.diag(*([1]*k + [-k] + [0]*(dimension-k-1)))))
    return tuple(values)


def decompose(matrix):
    return clean({(i,): sp.trace(b.H*matrix)/sp.trace(b.H*b)
                  for i, b in enumerate(local_basis(matrix.rows))})


@lru_cache(maxsize=4096)
def local_product(dimension, left, right):
    basis = local_basis(dimension)
    return tuple((key[0], coefficient) for key, coefficient in
                 decompose(basis[left]*basis[right]).items())


class Algebra:
    def __init__(self, problem, scalar, *, max_products=100000, max_terms=8192):
        if set(problem) - {"spaces", "sites", "operators", "relations", "unknown"}:
            raise ValueError("Unknown problem field.")
        self.scalar, self.spaces = scalar, {}
        self.max_products, self.max_terms, self.products = max_products, max_terms, 0
        for name, space in problem["spaces"].items():
            if set(space) - {"operators", "parity"} or not space.get("operators"):
                raise ValueError("A finite space supplies named matrices and optional parity.")
            matrices = {key: sp.ImmutableMatrix([[scalar(x) for x in row] for row in rows])
                        for key, rows in space["operators"].items()}
            dimension = next(iter(matrices.values())).rows
            if dimension < 1 or any(m.shape != (dimension, dimension) for m in matrices.values()):
                raise ValueError("Local operators require a common positive square dimension.")
            parity = space.get("parity", [1]*dimension)
            if len(parity) != dimension or any(type(p) is not int or p not in (-1, 1) for p in parity):
                raise ValueError("Parity gives one +1/-1 per local basis state.")
            self.spaces[name] = (dimension, matrices, sp.ImmutableMatrix(sp.diag(*parity)))
        sites = problem["sites"]
        if not isinstance(sites, list) or not sites or any(s not in self.spaces for s in sites):
            raise ValueError("Supply a nonempty list of explicitly ordered, defined finite factors.")
        self.sites = [self.spaces[s] for s in sites]
        self.identity = (0,)*len(sites)
        self.definitions = problem.get("operators", {})
        self.cache = {}
        self.unknown_name, self.unknown_value = None, None

    def add(self, values):
        result = defaultdict(lambda: sp.Integer(0))
        for terms in values:
            for word, value in terms.items():
                result[word] += value
        result = clean(result)
        if len(result) > self.max_terms:
            raise BudgetExceeded("Canonical term budget exceeded.")
        return result

    def scale(self, coefficient, terms):
        return clean({word: coefficient*value for word, value in terms.items()})

    def multiply(self, left, right):
        result = defaultdict(lambda: sp.Integer(0))
        for a, av in left.items():
            for b, bv in right.items():
                choices = [local_product(site[0], i, j) for site, i, j in zip(self.sites, a, b)]
                count = sp.prod(len(c) for c in choices)
                self.products += int(count)
                if self.products > self.max_products:
                    raise BudgetExceeded("Canonical product budget exceeded.")
                for members in product(*choices):
                    word = tuple(m[0] for m in members)
                    result[word] += av*bv*sp.prod(m[1] for m in members)
                if len(result) > self.max_terms:
                    raise BudgetExceeded("Canonical intermediate term budget exceeded.")
        return clean(result)

    def local(self, factor, name):
        if type(factor) is not int or not 0 <= factor < len(self.sites):
            raise ValueError("Invalid factor index.")
        if (factor, name) in self.cache:
            return self.cache[factor, name]
        _, matrices, parity = self.sites[factor]
        matrix = matrices[name]
        even, odd = (matrix + parity*matrix*parity)/2, (matrix - parity*matrix*parity)/2
        result = []
        for component, graded in ((even, False), (odd, True)):
            terms = {self.identity: sp.Integer(1)}
            for index in range(factor + 1):
                local_matrix = component if index == factor else self.sites[index][2] if graded else None
                if local_matrix is None:
                    continue
                embedded = {}
                for (basis_id,), coefficient in decompose(local_matrix).items():
                    word = list(self.identity); word[index] = basis_id
                    embedded[tuple(word)] = coefficient
                terms = self.multiply(terms, embedded)
            result.append(terms)
        value = self.add(result)
        self.cache[factor, name] = value
        return value

    def expression(self, node, stack=()):
        if type(node) is int and node in (0, 1):
            return {self.identity: sp.Integer(1)} if node else {}
        if isinstance(node, str):
            if node == self.unknown_name:
                return self.unknown_value
            if node in stack or node not in self.definitions:
                raise ValueError("Unknown or cyclic operator reference: " + node)
            # Definitions involving an unknown must not be cached across evaluations.
            return self.expression(self.definitions[node], (*stack, node))
        if not isinstance(node, dict) or len(node) != 1:
            raise ValueError("Operator expression needs exactly one operation.")
        op, value = next(iter(node.items()))
        if op in ("local", "sum", "product", "scale", "commutator", "anticommutator") and not isinstance(value, list):
            raise ValueError(op + " requires an explicit operand list.")
        if op == "local":
            if not isinstance(value, list) or len(value) != 2:
                raise ValueError("local uses [ordered factor index, defined operator name].")
            return self.local(*value)
        if op == "sum":
            return self.add(self.expression(x, stack) for x in value)
        if op == "scale":
            if len(value) != 2:
                raise ValueError("scale uses exactly [coefficient, expression].")
            return self.scale(self.scalar(value[0]), self.expression(value[1], stack))
        if op in ("product", "commutator", "anticommutator"):
            if op != "product":
                if len(value) != 2: raise ValueError("A bracket has two operands.")
                a, b = [self.expression(x, stack) for x in value]
                return self.add((self.multiply(a, b), self.scale(-1 if op == "commutator" else 1,
                                                                              self.multiply(b, a))))
            result = {self.identity: sp.Integer(1)}
            for item in value:
                result = self.multiply(result, self.expression(item, stack))
            return result
        if op == "adjoint":
            return clean({word: sp.conjugate(coefficient) for word, coefficient in self.expression(value, stack).items()})
        raise ValueError("Unsupported operator operation: " + str(op))

    def residuals(self, relations):
        if not isinstance(relations, list) or not relations:
            raise ValueError("Supply a nonempty list of left/right equalities.")
        for relation in relations:
            if set(relation) != {"left", "right"}: raise ValueError("A relation has left and right expressions.")
            yield self.add((self.expression(relation["left"]), self.scale(-1, self.expression(relation["right"]))))

    def render(self, terms):
        return [{"coefficient": str(value), "basis_ids": list(word)} for word, value in sorted(terms.items())]

    def basis_definitions(self):
        return {str(d): [[[str(x) for x in row] for row in b.tolist()] for b in local_basis(d)]
                for d in sorted({site[0] for site in self.sites})}


def evaluate(problem, scalar, operation="check"):
    """Expand named operators, check relations or solve a real-linear unknown.

    Unknown bases may be redundant. Coefficient freedom and distinct operator
    freedom are reported separately; the zero operator is not a new symmetry.
    Expansion returns ordinary tensor products, including all parity strings.
    It cannot also accept unchecked relations or an unsolved unknown.
    """
    if operation not in {"expand", "check", "solve"}:
        raise ValueError("Unknown operation.")
    if operation == "expand" and ("relations" in problem or "unknown" in problem):
        raise ValueError("Expansion accepts defined operators only; use check or solve for constraints.")
    algebra = Algebra(problem, scalar)
    result = {"scope": "the supplied finite tensor representation and declared constraints only",
              "phase_assessment": "not_assessed", "site_dimensions": [s[0] for s in algebra.sites],
              "local_basis_matrices": algebra.basis_definitions(),
              "budgets": {"canonical_products": algebra.max_products, "canonical_terms": algebra.max_terms}}
    if operation == "expand":
        if not isinstance(algebra.definitions, dict) or not algebra.definitions:
            raise ValueError("Expansion requires named operator definitions.")
        expanded = {name: algebra.expression(name) for name in algebra.definitions}
        return {**result, "status": "expanded", "representation": "ordinary_tensor_product",
                "operators": {name: {"terms": algebra.render(terms),
                    "support": sorted({i for word in terms for i, basis_id in enumerate(word) if basis_id})}
                    for name, terms in expanded.items()},
                "products_evaluated": algebra.products}
    if operation == "check":
        if "unknown" in problem: raise ValueError("Check requires all operators to be defined.")
        residuals = list(algebra.residuals(problem["relations"]))
        return {**result, "status": "relations_hold" if not any(residuals) else "relations_do_not_hold",
                "relations": [{"holds": not r, "residual": algebra.render(r)} for r in residuals],
                "products_evaluated": algebra.products}
    unknown = problem["unknown"]
    if set(unknown) != {"name", "basis"} or not isinstance(unknown["name"], str) or unknown["name"] in algebra.definitions:
        raise ValueError("One unknown supplies a distinct name and an explicit operator basis.")
    if not isinstance(unknown["basis"], list) or not unknown["basis"]:
        raise ValueError("Supply a nonempty finite basis for the unknown real coefficients.")
    basis = [algebra.expression(x) for x in unknown["basis"]]
    coefficients = tuple(sp.Dummy("c%d" % i, real=True) for i in range(len(basis)))
    algebra.unknown_name = unknown["name"]
    algebra.unknown_value = algebra.add(algebra.scale(c, b) for c, b in zip(coefficients, basis))
    residuals = list(algebra.residuals(problem["relations"]))
    expressions = [part for r in residuals for value in r.values() for part in (sp.re(value).expand(), sp.im(value).expand())]
    try:
        matrix, rhs = sp.linear_eq_to_matrix(expressions, coefficients)
    except NonlinearError as exc:
        raise ValueError("Nonlinear unknowns are outside this linear solver.") from exc
    if matrix.free_symbols or rhs.free_symbols:
        raise Unresolved("Parametric linear solving needs rank-stratum and denominator conditions; this finite solve does not establish their coverage.")
    rows, pivots = matrix.row_join(rhs).rref(iszerofunc=exact_zero)
    if len(coefficients) in pivots:
        return {**result, "status": "no_solution_in_declared_span", "coefficient_count": len(coefficients)}
    particular = sp.zeros(len(coefficients), 1)
    for row, pivot in enumerate(pivots):
        particular[pivot] = rows[row, -1]
    nullspace = matrix.nullspace(iszerofunc=exact_zero)
    as_operator = lambda vector: algebra.add(algebra.scale(c, b) for c, b in zip(vector, basis))
    particular_op = as_operator(particular)
    directions = [as_operator(v) for v in nullspace]
    words = sorted({word for d in directions for word in d})
    columns = sp.Matrix(len(words), len(directions), lambda i, j: directions[j].get(words[i], 0))
    # Unknown coefficients are real even when the operators are not Hermitian.
    real_columns = columns.applyfunc(sp.re).col_join(columns.applyfunc(sp.im))
    if real_columns.free_symbols:
        raise Unresolved("The operator-space dimension needs rank-stratum conditions; constant constraint rank does not establish their coverage.")
    _, independent = real_columns.rref(iszerofunc=exact_zero)
    vectors = [nullspace[i] for i in independent]
    replay = []
    algebra.unknown_value = particular_op
    replay.extend(algebra.residuals(problem["relations"]))
    for i in independent:
        algebra.unknown_value = algebra.add((particular_op, directions[i]))
        replay.extend(algebra.residuals(problem["relations"]))
    if any(replay): raise RuntimeError("Internal solution substitution failed.")
    return {**result, "status": "solution_space", "coefficient_field": "real",
            "coefficient_count": len(coefficients), "coefficient_nullity": len(nullspace),
            "operator_freedom_dimension": len(independent), "complete_in_declared_span": True,
            "particular_coefficients": [str(v) for v in particular],
            "particular_operator": algebra.render(particular_op),
            "coefficient_directions": [[str(v) for v in vector] for vector in vectors],
            "operator_directions": [algebra.render(directions[i]) for i in independent],
            "note": "All real combinations of these directions plus the particular solution. This includes zero when homogeneous; no symmetry or phase classification follows.",
            "products_evaluated": algebra.products}
