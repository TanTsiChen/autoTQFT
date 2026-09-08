"""Resolve keyed coefficients and ordered operator placements on finite supports."""

from dataclasses import dataclass

import sympy as sp

from .expressions import check, evaluate, key, object_keys, require, scalar


def resolve_fields(definitions, tables, geometry, domains, parameters):
    require(isinstance(definitions, dict) and isinstance(tables, dict) and set(definitions) == set(tables),
            "field values must match field declarations")
    result = {}
    for name, definition in definitions.items():
        require(isinstance(name, str) and name, "invalid field ID")
        object_keys(definition, ("kind",), ("domain",), "field")
        kind = definition["kind"]
        require(kind in ("factor", "occurrence", "pattern"), "unknown field key kind")
        if kind == "factor":
            require("domain" not in definition, "factor fields use the physical factor set")
            expected = set(geometry.factors)
        else:
            domain = definition.get("domain")
            require(isinstance(domain, str) and domain in domains, "unknown field domain")
            expected = domains[domain]["patterns"] if kind == "pattern" else {r["key"] for r in domains[domain]["records"]}
            require(kind != "pattern" or domains[domain]["anchored"], "pattern field needs a translated domain")
        values = {}
        require(isinstance(tables[name], list), "field values must be key/value records")
        for item in tables[name]:
            object_keys(item, ("key", "value"), where="field entry")
            field_key = key(item["key"])
            require(field_key not in values, "duplicate field key")
            require(check(item["value"], parameters=parameters) == "scalar", "field value is not scalar")
            values[field_key] = scalar(evaluate(item["value"], {"parameters": parameters}))
        require(set(values) == expected, f"field {name}: keys do not cover exactly its declared domain")
        result[name] = {**definition, "values": values}
    return result


@dataclass(frozen=True)
class Placement:
    factor: int
    space: str
    operator: str
    winding: tuple[int, ...]
    adjoint: bool = False


@dataclass(frozen=True)
class Term:
    coefficient: sp.Expr
    operators: tuple[Placement, ...]
    source: tuple
    generated_adjoint: bool = False


def resolve_terms(definitions, domains, fields, geometry, spaces, assignment, parameters):
    """Standalone coupling interpretation on already resolved component inputs."""
    require(isinstance(definitions, list), "terms must be a list")
    ids, terms = set(), []
    for definition in definitions:
        object_keys(definition, ("id", "domain", "coefficient", "operators"), ("hc",), "term")
        name, domain_name = definition["id"], definition["domain"]
        require(isinstance(name, str) and name and name not in ids, "invalid or duplicate term ID")
        ids.add(name)
        require(isinstance(domain_name, str) and domain_name in domains, f"undefined term domain: {domain_name}")
        domain = domains[domain_name]
        require(type(definition.get("hc", False)) is bool, "hc must be Boolean")
        require(isinstance(definition["operators"], list), "operators must be an ordered list")
        for operand in definition["operators"]:
            require(isinstance(operand, list) and len(operand) == 3, "operator binding needs space, operator, member")
            space, operator, member = operand
            require(all(isinstance(x, str) and x for x in operand), "operator bindings need nonempty IDs")
            require(space in spaces and operator in spaces[space].definitions, f"undefined local operator: {space}/{operator}")
            require(member in domain["members"], f"undefined operand member: {member}")
        require(check(definition["coefficient"], parameters=parameters, members=domain["members"],
                      values=domain["values"], fields=fields, dimension=geometry.dimension,
                      anchored=domain["anchored"], domain=domain_name) == "scalar", "term coefficient must be scalar")
        for record in domain["records"]:
            coefficient = scalar(evaluate(definition["coefficient"], {
                "parameters": parameters, "fields": fields, "record": record,
                "domain": domain_name, "shape": geometry.shape,
            }))
            operators = []
            for space, operator, member in definition["operators"]:
                resolved = record["members"][member]
                factor = geometry.index[resolved["factor"]]
                require(assignment[factor] == space, f"{name}: operator space differs from assigned factor space")
                operators.append(Placement(factor, space, operator, resolved["winding"]))
            source = name, domain_name, record["key"]
            terms.append(Term(coefficient, tuple(operators), source))
            if definition.get("hc", False):
                adjoint = tuple(Placement(p.factor, p.space, p.operator, p.winding, True) for p in reversed(operators))
                terms.append(Term(sp.conjugate(coefficient), adjoint, source, True))
    return tuple(terms)
