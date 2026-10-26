"""Compose geometry, local actions and coupling records into an exact operator.

The interpreter does not determine a ground-state sector, require stability
proofs or judge a phase. Its column action is also the small reference for
downstream Hamiltonian construction, without implementing an eigensolver.
"""

from __future__ import annotations

from collections import defaultdict
from copy import deepcopy
from dataclasses import dataclass
from itertools import product
import math

import sympy as sp

from .couplings import Term, resolve_fields, resolve_terms
from .expressions import check, constant, evaluate, key, object_keys, require
from .geometry import Geometry, resolve_domains
from .operators import LocalSpace, clean


FORMAT = "lattice-model@v2"
CANDIDATE_FORMAT = "lattice-model-candidate-1"


def resolve_spaces(document):
    """Standalone local interpretation, including the selected boundary maps."""
    require(isinstance(document["local_spaces"], dict), "local_spaces must be an object")
    parameters = {name: constant(value) for name, value in document["instance"].get("parameters", {}).items()}
    boundary = document.get("boundary", {})
    require(isinstance(boundary, dict) and set(boundary) <= set(document["local_spaces"]), "unknown boundary local space")
    dimension = len(document["instance"]["shape"])
    spaces = {}
    for name, definition in document["local_spaces"].items():
        require(isinstance(name, str) and name, "invalid local-space ID")
        cycles = boundary.get(name, [])
        require(isinstance(cycles, list) and (not cycles or len(cycles) == dimension), "boundary cycle count mismatch")
        space = LocalSpace(definition, parameters, cycles)
        require(space.dimension is not None,
                "General-boson occupation spaces are unsupported by the current lattice contract; "
                "a numerical truncation scheme must be qualified before enabling this input. "
                "Do not substitute a finite physical model or drop its particle-number condition.")
        spaces[name] = space
    return spaces


def assign_spaces(geometry, spaces, assignment):
    if isinstance(assignment, dict):
        require(set(assignment) == set(geometry.positions), "assignment must cover every basis factor")
        result = {factor: assignment[factor[1]] for factor in geometry.factors}
    else:
        require(isinstance(assignment, list), "invalid factor assignment")
        result = {}
        for item in assignment:
            object_keys(item, ("factor", "space"), where="factor assignment")
            factor = key(item["factor"])
            require(factor not in result, "duplicate factor assignment")
            result[factor] = item["space"]
        require(set(result) == set(geometry.factors), "assignment must cover exactly the finite factors")
    require(all(isinstance(name, str) and name in spaces for name in result.values()), "assignment uses an undefined local space")
    return tuple(result[factor] for factor in geometry.factors)


@dataclass
class InterpretedModel:
    document: dict
    geometry: Geometry
    spaces: dict[str, LocalSpace]
    assignment: tuple[str, ...]
    domains: dict
    fields: dict
    terms: tuple[Term, ...]

    @property
    def dimension(self):
        dims = [self.spaces[name].dimension for name in self.assignment]
        return None if any(d is None for d in dims) else math.prod(dims)

    def valid_state(self, state):
        return isinstance(state, tuple) and len(state) == len(self.assignment) and all(
            self.spaces[name].valid_state(q) for name, q in zip(self.assignment, state))

    def full_basis(self):
        require(self.dimension is not None, "supply retained occupation states for an infinite space")
        return product(*(range(self.spaces[name].dimension) for name in self.assignment))

    def column(self, state):
        """Full exact H action on one reference ket, including outside a later projection."""
        require(self.valid_state(state), "invalid product-basis state")
        result = defaultdict(lambda: sp.Integer(0))
        for term in self.terms:
            current = {state: term.coefficient}
            for operand in reversed(term.operators):
                following = defaultdict(lambda: sp.Integer(0))
                local = self.spaces[operand.space]
                for ket, amplitude in current.items():
                    old = ket[operand.factor]
                    for new, element in local.action(operand.operator, old, operand.winding, operand.adjoint).items():
                        sign = 1
                        if local.parity(new) != local.parity(old):
                            sign = math.prod(self.spaces[self.assignment[j]].parity(ket[j]) for j in range(operand.factor))
                        destination = ket[:operand.factor] + (new,) + ket[operand.factor+1:]
                        following[destination] += sign*amplitude*element
                current = clean(following)
            for destination, amplitude in current.items():
                result[destination] += amplitude
        return clean(result)

    def matrix(self, basis):
        """J_dagger H J for the explicitly supplied ordered basis; no eigensolve."""
        basis = list(basis)
        require(all(self.valid_state(q) for q in basis) and len(basis) == len(set(basis)), "invalid or duplicate retained state")
        columns = [self.column(q) for q in basis]
        return sp.ImmutableMatrix(len(basis), len(basis), lambda i, j: columns[j].get(basis[i], 0))

    def summary(self):
        return {"format": self.document["format"], "factors": len(self.geometry.factors), "full_dimension": self.dimension,
                "domains": {name: {"retained": len(d["records"]), "omitted": len(d["omitted"])} for name, d in self.domains.items()},
                "contributions": len(self.terms), "meaning": "interpreted operator; no phase or stability verdict"}


def interpret(document):
    """Validate and resolve a v2 model, or read the declared candidate predecessor.

    Caller mutations cannot alter this interpretation. Resolved objects are
    read-only by contract; instantiate again when changing physical inputs.
    """
    object_keys(document, ("format", "units", "lattice", "local_spaces", "assignment", "domains", "terms", "instance"),
                ("id", "reference_order", "boundary", "fields", "conditions", "source_map"), "model")
    require(document["format"] in (FORMAT, CANDIDATE_FORMAT), "unsupported lattice format")
    require("id" not in document or isinstance(document["id"], str) and bool(document["id"]), "id must be a nonempty string")
    require("source_map" not in document or isinstance(document["source_map"], dict), "source_map must be an object")
    document = deepcopy(document)
    object_keys(document["units"], ("energy", "length"), where="units")
    require(all(isinstance(x, str) and x for x in document["units"].values()), "units need reference-unit labels")
    instance = document["instance"]
    object_keys(instance, ("shape", "periodic"), ("parameters", "fields"), "instance")
    require(isinstance(instance.get("parameters", {}), dict), "parameters must be an object")
    require(all(isinstance(k, str) and k for k in instance.get("parameters", {})), "invalid parameter ID")
    parameters = {name: constant(value) for name, value in instance.get("parameters", {}).items()}
    geometry = Geometry(document["lattice"], instance, document.get("reference_order"))
    require(isinstance(document.get("conditions", []), list), "conditions must be a list")
    for condition in document.get("conditions", []):
        require(check(condition, parameters=parameters, dimension=geometry.dimension) == "boolean", "family condition must be Boolean")
        require(evaluate(condition, {"parameters": parameters, "shape": geometry.shape}), "instance violates a declared family condition")
    spaces = resolve_spaces(document)
    assignment = assign_spaces(geometry, spaces, document["assignment"])
    domains = resolve_domains(geometry, document["domains"], parameters)
    fields = resolve_fields(document.get("fields", {}), instance.get("fields", {}), geometry, domains, parameters)
    terms = resolve_terms(document["terms"], domains, fields, geometry, spaces, assignment, parameters)
    return InterpretedModel(document, geometry, spaces, assignment, domains, fields, terms)
