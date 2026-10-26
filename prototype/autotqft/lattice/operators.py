"""Finite local matrices and occupation-basis actions, including exact adjoints."""

from __future__ import annotations

from collections import defaultdict
from copy import deepcopy

import sympy as sp

from .expressions import check, evaluate, object_keys, require, scalar


def clean(values):
    expanded = {key: sp.expand(value) for key, value in values.items() if value != 0}
    return {key: value for key, value in expanded.items() if value != 0}


def matrix_equal(a, b):
    return a.shape == b.shape and all(sp.simplify(x-y) == 0 for x, y in zip(a, b))


def standard_local_space(family, *, cutoff=None, twice_spin=None):
    """Return an ordinary exact v2 definition, with explicit local conventions.

    Spins use hbar=1, descending m, and S (not Pauli) normalization. Fermions
    use |0>, |up>, |down>, c†up c†down|0> for the spinful case, and |0>, |1>
    for spinless. Their local parity is the grading used by the existing
    geometry/compiler. Hard-core bosons have commuting distinct factors.

    ``boson`` requires an inclusive finite occupation cutoff. Its ladder
    matrices describe the truncated model; they do not claim cutoff convergence
    or replace projection of a completed infinite-space operator expression.
    This helper does not enable general-boson contract support: a numerical
    cutoff cannot be relabelled as a finite physical input to bypass that scope.
    ``p`` is exp(i*pi*N) for particles; ``rz`` is exp(i*pi*Sz) for spins.
    These physical string factors do not change the declared grading.
    Custom spaces continue to use LocalSpace directly.

    ``spin`` takes an exact nonnegative integer ``twice_spin=2*s``; this
    includes the one-dimensional s=0 representation. Named small spins are
    conveniences using the same ladder construction, not supported-size caps.
    """
    families = {"spinless_fermion", "spinful_fermion", "hardcore_boson", "boson",
                "spin", "spin_half", "spin_one", "spin_three_half"}
    if not isinstance(family, str) or family not in families:
        raise ValueError("Unknown standard local-space family.")
    if family == "boson":
        if type(cutoff) is not int or cutoff < 0:
            raise ValueError("Bosons require an explicit nonnegative occupation cutoff.")
    elif cutoff is not None:
        raise ValueError("An occupation cutoff applies only to bosons.")
    if family == "spin":
        if type(twice_spin) is not int or twice_spin < 0:
            raise ValueError("General spin requires an exact nonnegative integer twice_spin=2*s.")
    elif twice_spin is not None:
        raise ValueError("twice_spin applies only to the general spin representation.")
    is_spin = family == "spin" or family.startswith("spin_")

    def matrix(rows):
        return {"matrix": rows}

    def adjoint(name):
        return {"expression": {"adjoint": {"operator": name}}}

    def product(*names):
        return {"expression": {"product": [{"operator": name} for name in names]}}

    if family == "spinful_fermion":
        labels, parity = ["empty", "up", "down", "up_down"], [1, -1, -1, 1]
        operators = {"u": matrix([[0, 1, 0, 0], [0, 0, 0, 0], [0, 0, 0, 1], [0, 0, 0, 0]]),
                     "d": matrix([[0, 0, 1, 0], [0, 0, 0, -1], [0, 0, 0, 0], [0, 0, 0, 0]]),
                     "ud": adjoint("u"), "dd": adjoint("d"),
                     "nu": product("ud", "u"), "nd": product("dd", "d")}
    elif family in {"spinless_fermion", "hardcore_boson", "boson"}:
        dimension = cutoff+1 if family == "boson" else 2
        labels = list(range(dimension))
        parity = [1, -1] if family == "spinless_fermion" else [1]*dimension
        annihilator = [[0]*dimension for _ in range(dimension)]
        for n in range(1, dimension):
            annihilator[n-1][n] = {"sqrt": n}
        operators = {"a": matrix(annihilator), "ad": adjoint("a"), "n": product("ad", "a")}
    else:
        dimension = twice_spin+1 if family == "spin" else {"spin_half": 2, "spin_one": 3, "spin_three_half": 4}[family]
        labels, parity = list(range(dimension)), [1]*dimension
        plus, z = [[0]*dimension for _ in range(dimension)], [[0]*dimension for _ in range(dimension)]
        for n in range(dimension):
            z[n][n] = {"rational": [dimension-1-2*n, 2]}
            if n:
                plus[n-1][n] = {"sqrt": n*(dimension-n)}
        operators = {"plus": matrix(plus), "minus": adjoint("plus"), "z": matrix(z),
            "x": {"expression": {"scale": [{"rational": [1, 2]}, {"sum": [
                {"operator": "plus"}, {"operator": "minus"}]}]}},
            "y": {"expression": {"scale": [{"complex": [0, {"rational": [-1, 2]}]}, {"sum": [
                {"operator": "plus"}, {"scale": [-1, {"operator": "minus"}]}]}]}}}
    diagonal = [[0]*len(labels) for _ in labels]
    for i in range(len(labels)):
        if is_spin:
            power = (len(labels)-1-2*i) % 4
            diagonal[i][i] = (1, {"complex": [0, 1]}, -1, {"complex": [0, -1]})[power]
        else:
            diagonal[i][i] = parity[i] if family == "spinful_fermion" else (-1)**i
    operators["rz" if is_spin else "p"] = matrix(diagonal)
    return {"basis": {"states": labels}, "parity": parity, "operators": operators}


class LocalSpace:
    """An exact local space; occupation cutoffs are supplied only to projection.

    The finite reference basis diagonalizes fermion parity. Matrix operators
    need not be homogeneous: transition parity determines their graded action.
    """

    def __init__(self, definition, parameters=None, cycles=None):
        object_keys(definition, ("basis", "operators"), ("parity",), "local space")
        definition = deepcopy(definition)
        self.parameters = parameters or {}
        basis = definition["basis"]
        object_keys(basis, (), ("states", "occupations"), "local basis")
        require(("states" in basis) != ("occupations" in basis), "choose one local basis form")
        require(all(isinstance(value, list) for value in basis.values()), "basis states/occupations must be a list")
        self.components = tuple(basis.get("occupations", []))
        self.labels = tuple(basis.get("states", []))
        labels = self.components or self.labels
        require(labels and all(type(x) in (str, int) for x in labels) and
                len(labels) == len(set(labels)), "invalid or duplicate basis/component labels")
        self.dimension = None if self.components else len(self.labels)
        require("parity" not in definition or isinstance(definition["parity"], list), "parity must be a list")
        self.parities = tuple(definition.get("parity", [1]*self.dimension if self.dimension else []))
        require((not self.parities) if self.components else
                len(self.parities) == self.dimension and all(type(x) is int and x in (-1, 1) for x in self.parities),
                "parity must give a sign per finite basis state; occupations here are bosonic")
        self.definitions = definition["operators"]
        require(isinstance(self.definitions, dict), "operators must be an object")
        self._matrices = {}
        self._transport = {}
        self._shifts = {}
        for name in self.definitions:
            require(isinstance(name, str) and name, "invalid operator ID")
            self._check_operator({"operator": name}, ())
        self.cycles = []
        for cycle in cycles or []:
            if self.dimension:
                object_keys(cycle, ("unitary",), where="boundary cycle")
                unitary = self._literal_matrix(cycle["unitary"])
                require(matrix_equal(unitary*unitary.H, sp.eye(self.dimension)), "boundary matrix is not unitary")
                parity = sp.diag(*self.parities)
                require(matrix_equal(unitary*parity, parity*unitary), "boundary action does not fix fermion parity")
                for previous in self.cycles:
                    commutator = unitary*previous*unitary.H*previous.H
                    require(matrix_equal(commutator, commutator[0, 0]*sp.eye(self.dimension)),
                            "boundary automorphisms do not commute")
                self.cycles.append(unitary)
            else:
                object_keys(cycle, ("occupation_phases_pi",), where="boson boundary cycle")
                require(isinstance(cycle["occupation_phases_pi"], list), "occupation phases must be a list")
                phases = tuple(self._scalar(x) for x in cycle["occupation_phases_pi"])
                require(len(phases) == len(self.components) and all(x.is_Rational for x in phases),
                        "occupation phases must be rational multiples of pi")
                self.cycles.append(phases)
        if self.dimension:
            for name in self.definitions:
                self.matrix(name)

    def _scalar(self, node):
        require(check(node, parameters=self.parameters) == "scalar", "local coefficient must be scalar")
        return scalar(evaluate(node, {"parameters": self.parameters}))

    def _literal_matrix(self, rows):
        require(self.dimension and isinstance(rows, list) and len(rows) == self.dimension and
                all(isinstance(row, list) and len(row) == self.dimension for row in rows), "wrong local matrix dimension")
        return sp.ImmutableMatrix([[self._scalar(x) for x in row] for row in rows])

    def _check_operator(self, expression, stack):
        require(isinstance(expression, dict) and len(expression) == 1, "invalid operator expression")
        op, arg = next(iter(expression.items()))
        if op == "operator":
            require(isinstance(arg, str) and arg in self.definitions, f"undefined operator: {arg}")
            require(arg not in stack, f"cyclic operator definition: {arg}")
            definition = self.definitions[arg]
            require(isinstance(definition, dict) and len(definition) == 1, "choose one operator definition")
            kind, value = next(iter(definition.items()))
            if kind == "matrix":
                self._literal_matrix(value)
            elif kind == "expression":
                self._check_operator(value, (*stack, arg))
            elif kind == "basis_action":
                require(bool(self.components), "basis_action uses an occupation basis in this profile")
                object_keys(value, ("argument", "result"), where="basis action")
                require(isinstance(value["argument"], str) and value["argument"], "invalid state binder")
                require(check(value["result"], parameters=self.parameters, components=self.components,
                              variables=(value["argument"],)) == "transitions", "invalid basis action")
                self._shifts[arg] = self._action_shifts(value["result"])
            else:
                require(False, f"unsupported local definition: {kind}")
        elif op in ("product", "sum"):
            require(isinstance(arg, list), "operator sum/product must be a list")
            for child in arg:
                self._check_operator(child, stack)
        elif op == "scale":
            require(isinstance(arg, list) and len(arg) == 2, "operator scale arity")
            self._scalar(arg[0])
            self._check_operator(arg[1], stack)
        elif op == "adjoint":
            self._check_operator(arg, stack)
        else:
            require(False, f"unsupported operator operation: {op}")

    def _action_shifts(self, node):
        op, arg = next(iter(node.items()))
        if op == "if":
            return self._action_shifts(arg[1]) | self._action_shifts(arg[2])
        require(op == "transitions", "action result must be transitions or if")

        def displacement(state):
            if "variable" in state:
                return (0,)*len(self.components)
            require(set(state) == {"shift"}, "adjoint requires fixed occupation shifts")
            part = state["shift"]
            result = list(displacement(part["state"]))
            result[self.components.index(part["component"])] += part["by"]
            return tuple(result)

        return {displacement(t["state"]) for t in arg}

    def valid_state(self, state):
        if self.dimension:
            return type(state) is int and 0 <= state < self.dimension
        return isinstance(state, tuple) and len(state) == len(self.components) and all(type(x) is int and x >= 0 for x in state)

    def parity(self, state):
        return self.parities[state] if self.dimension else 1

    def _apply(self, expression, state, adjoint=False):
        op, arg = next(iter(expression.items()))
        if op == "operator":
            kind, value = next(iter(self.definitions[arg].items()))
            if kind == "expression":
                return self._apply(value, state, adjoint)
            if kind == "matrix":
                matrix = self.matrix(arg)
                if adjoint:
                    matrix = matrix.H
                return {i: matrix[i, state] for i in range(self.dimension) if matrix[i, state] != 0}
            if adjoint:
                result = {}
                # Every output is a fixed shift of its input. Invert those
                # shifts, then evaluate the original action at each preimage.
                # This derives the adjoint without an asserted partner name.
                for shift in self._shifts[arg]:
                    candidate = tuple(q-delta for q, delta in zip(state, shift))
                    if self.valid_state(candidate):
                        value_at_state = self._apply(expression, candidate).get(state, 0)
                        result[candidate] = sp.conjugate(value_at_state)
                return clean(result)
            context = {"parameters": self.parameters, "components": self.components,
                       "variables": {value["argument"]: state}}
            result = defaultdict(lambda: sp.Integer(0))
            for destination, amplitude in evaluate(value["result"], context):
                require(self.valid_state(destination), "basis action left the exact local space")
                result[destination] += amplitude
            return clean(result)
        if op == "adjoint":
            return self._apply(arg, state, not adjoint)
        if op == "scale":
            coefficient = self._scalar(arg[0])
            if adjoint:
                coefficient = sp.conjugate(coefficient)
            return clean({q: coefficient*a for q, a in self._apply(arg[1], state, adjoint).items()})
        if op == "sum":
            result = defaultdict(lambda: sp.Integer(0))
            for child in arg:
                for q, amplitude in self._apply(child, state, adjoint).items():
                    result[q] += amplitude
            return clean(result)
        require(op == "product", "unknown operator action")
        result = {state: sp.Integer(1)}
        for child in (arg if adjoint else reversed(arg)):
            following = defaultdict(lambda: sp.Integer(0))
            for q, amplitude in result.items():
                for destination, local in self._apply(child, q, adjoint).items():
                    following[destination] += amplitude*local
            result = clean(following)
        return result

    def matrix(self, name):
        require(self.dimension is not None, "an infinite local space has no full finite matrix")
        if name not in self._matrices:
            definition = self.definitions[name]
            if "matrix" in definition:
                self._matrices[name] = self._literal_matrix(definition["matrix"])
            else:
                columns = [self._apply({"operator": name}, q) for q in range(self.dimension)]
                self._matrices[name] = sp.ImmutableMatrix(self.dimension, self.dimension,
                                                        lambda i, j: columns[j].get(i, 0))
        return self._matrices[name]

    def action(self, name, state, winding=(), adjoint=False):
        require(name in self.definitions and self.valid_state(state), "invalid operator or local state")
        require(all(type(w) is int for w in winding), "noninteger winding")
        require(not self.cycles or len(winding) == len(self.cycles), "winding/cycle count mismatch")
        if self.dimension and self.cycles and any(winding):
            cache_key = name, tuple(winding), adjoint
            if cache_key not in self._transport:
                unitary = sp.eye(self.dimension)
                for cycle, w in zip(self.cycles, winding):
                    unitary = unitary*(cycle**w)
                matrix = self.matrix(name).H if adjoint else self.matrix(name)
                self._transport[cache_key] = (unitary*matrix*unitary.H).applyfunc(sp.simplify)
            matrix = self._transport[cache_key]
            return {q: matrix[q, state] for q in range(self.dimension) if matrix[q, state] != 0}
        result = self._apply({"operator": name}, state, adjoint)
        if self.components and self.cycles and any(winding):
            phases = [sum(w*cycle[j] for w, cycle in zip(winding, self.cycles))
                      for j in range(len(self.components))]
            result = {q: amplitude*sp.exp(sp.I*sp.pi*sum(
                theta*(b-a) for theta, a, b in zip(phases, state, q)))
                      for q, amplitude in result.items()}
        return clean(result)

    def project(self, name, states, *, adjoint=False):
        """Restrict the completed local action, retaining intermediate states."""
        states = list(states)
        require(all(self.valid_state(q) for q in states) and len(states) == len(set(states)), "invalid retained basis")
        columns = [self.action(name, q, (0,)*len(self.cycles), adjoint) for q in states]
        return sp.ImmutableMatrix(len(states), len(states), lambda i, j: columns[j].get(states[i], 0))
