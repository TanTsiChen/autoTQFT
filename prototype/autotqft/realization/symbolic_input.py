"""Freeze finite lattice semantics while lifting selected scalar couplings.

Geometry, domains, local actions and ordered placements are the public lattice
interpreter's. Parameter lifting is confined to term coefficients; a selected
parameter in a local matrix, incidence or field is unsupported. Physical
parameter conditions are retained separately from the formal algebraic domain.
"""

from copy import deepcopy

import sympy as sp

from autotqft.backends.symbolic import read_scalar, scalar_expression
from autotqft.lattice import FORMAT, interpret
from autotqft.lattice.expressions import constant, evaluate


def parameter_references(value):
    if isinstance(value, dict):
        if set(value) == {"parameter"}:
            return {value["parameter"]}
        return set().union(*(parameter_references(v) for v in value.values()))
    if isinstance(value, list):
        return set().union(*(parameter_references(v) for v in value))
    return set()


def coefficient_expression(node, selected, context):
    if not parameter_references(node) & set(selected):
        return scalar_expression(evaluate(node, context))
    op, value = next(iter(node.items()))
    convert = lambda x: coefficient_expression(x, selected, context)
    if op == "parameter":
        return {"symbol": value}
    if op in ("add", "multiply"):
        return {"add" if op == "add" else "mul": [convert(x) for x in value]}
    if op == "conjugate":
        return {"conj": convert(value)}
    if op == "complex":
        return {"add": [convert(value[0]), {"mul": [{"constant": "i"}, convert(value[1])]}]}
    raise ValueError("Selected couplings support polynomial terms and conjugation; this coefficient operation is unsupported.")


def physical_parameter_scope(document, parameters, specialization=None):
    """Retain model restrictions without claiming to solve their parameter domain.

    The algebraic continuation may contain nonphysical parameter values. Only
    an explicit substitution fixing every parameter used by a condition can
    establish that condition here; unspecified values never use the anchor.
    """
    conditions = [deepcopy(c) for c in document.get("conditions", [])
                  if parameter_references(c) & set(parameters)]
    if not conditions:
        return None
    result = {"algebra_domain": "formal_extension", "physical_conditions": conditions,
              "physical_domain_coverage": "not_established",
              "specialization_status": "not_resolved"}
    required = parameter_references(conditions) & set(parameters)
    if specialization is None or not required <= specialization.keys():
        return result
    values = {name: constant(value) for name, value in document["instance"].get("parameters", {}).items()}
    try:
        values.update({name: read_scalar(specialization[name]) for name in required})
        if any(values[name].free_symbols for name in required):
            return result
        checks = [evaluate(c, {"parameters": values, "shape": document["instance"]["shape"]}) for c in conditions]
        if any(type(value) is not bool for value in checks):
            return result
    except (ValueError, TypeError):
        return result
    return {**result, "specialization_status": "satisfies_model_conditions" if all(checks) else "violates_model_conditions",
            "condition_results": checks}


def prepare_symbolic_input(document, parameters):
    """Return an anchored exact finite operator problem and ordered occurrences.

    parameters maps existing instance parameter names to real/complex. The
    anchor uses their original values; every term occurrence, including a
    generated adjoint and repeated periodic contribution, is retained.
    """
    if document.get("format") != FORMAT:
        raise ValueError("Symbolic study requires released lattice-model@v2.")
    model = interpret(document)
    if model.dimension is None:
        raise ValueError("Symbolic study requires fixed finite local spaces.")
    original = document["instance"].get("parameters", {})
    if not isinstance(parameters, dict) or any(name not in original or kind not in ("real", "complex")
                                               for name, kind in parameters.items()):
        raise ValueError("Select existing couplings with explicit real/complex assumptions.")
    fixed = {k: v for k, v in document.items() if k not in ("terms", "instance", "id", "source_map", "conditions")}
    fixed["instance_fields"] = document["instance"].get("fields", {})
    if parameter_references(fixed) & set(parameters):
        raise ValueError("Selected couplings may occur only in term coefficients; physical structure must remain fixed.")
    concrete = {name: constant(value) for name, value in original.items()}
    if any(kind == "real" and concrete[name].is_real is not True for name, kind in parameters.items()):
        raise ValueError("A real coupling needs a real anchor.")
    spaces = {name: {"operators": {}, "parity": list(space.parities)} for name, space in model.spaces.items()}
    occurrences, terms = [], []
    definitions = {term["id"]: term for term in document["terms"]}
    for term in model.terms:
        name, domain, key = term.source
        record = next(r for r in model.domains[domain]["records"] if r["key"] == key)
        context = {"parameters": concrete, "fields": model.fields, "record": record,
                   "domain": domain, "shape": model.geometry.shape}
        coefficient = coefficient_expression(definitions[name]["coefficient"], parameters, context)
        if term.generated_adjoint:
            coefficient = {"conj": coefficient}
        lifted_anchor = read_scalar(scalar_expression(read_scalar(coefficient, concrete)))
        physical_anchor = read_scalar(scalar_expression(term.coefficient))
        if sp.expand(lifted_anchor-physical_anchor) != 0:
            raise ValueError("Lifted coefficient fails correspondence at the physical anchor.")
        ordered = []
        for placement in term.operators:
            local = model.spaces[placement.space]
            columns = [local.action(placement.operator, j, placement.winding, placement.adjoint)
                       for j in range(local.dimension)]
            matrix = [[columns[j].get(i, 0) for j in range(local.dimension)] for i in range(local.dimension)]
            operators = spaces[placement.space]["operators"]
            label = "placement_" + str(len(operators))
            operators[label] = [[scalar_expression(x) for x in row] for row in matrix]
            ordered.append({"local": [placement.factor, label]})
        terms.append({"scale": [coefficient, {"product": ordered}]})
        occurrences.append({"source": [name, domain, key], "generated_adjoint": term.generated_adjoint,
                            "coefficient": coefficient,
                            "placements": [{"factor": p.factor, "space": p.space, "operator": p.operator,
                                            "winding": list(p.winding), "adjoint": p.adjoint} for p in term.operators]})
    for name, space in model.spaces.items():
        # Keep named local actions available to research, including unused ones.
        for label in space.definitions:
            matrix = space.matrix(label)
            spaces[name]["operators"]["local_" + label] = [[scalar_expression(x) for x in row] for row in matrix.tolist()]
    physical_scope = physical_parameter_scope(document, parameters)
    return {"domain": {"field": "Q(zeta8)", "parameters": deepcopy(parameters)},
            "anchor": {name: scalar_expression(concrete[name]) for name in parameters},
            "problem": {"spaces": spaces, "sites": list(model.assignment), "operators": {"H": {"sum": terms}}},
            "geometry": {"factors": model.geometry.factors, "shape": model.geometry.shape},
            "basis_labels": {name: list(s.labels) for name, s in model.spaces.items()},
            "occurrences": occurrences, "dimension": model.dimension,
            **({"physical_parameter_scope": physical_scope} if physical_scope is not None else {}),
            "scope": ("formal algebraic extension of the fixed finite operator; physical applicability additionally requires the retained model conditions; no phase claim"
                      if physical_scope is not None else "fixed finite operator with selected scalar couplings; no phase claim")}
