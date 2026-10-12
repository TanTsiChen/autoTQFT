"""Prepare a lattice-v2 consumer view without proposal names or provenance.

Run on the trusted handoff side. The returned object is an ordinary physical
model, not a category/proposal envelope or a session-access control. Original
names, reference-unit labels and lineage remain in the caller's source record.
"""

from __future__ import annotations

import argparse
from decimal import Decimal
import json
from pathlib import Path

from autotqft.lattice.expressions import DefinitionError, load, require
from autotqft.lattice.model import FORMAT, interpret
from autotqft.lattice.physical_conditions import validate_conditions, describe_conditions
from autotqft.lattice.render import render


def _names(values, prefix):
    values = list(dict.fromkeys(values))
    neutral = [f"{prefix}{i}" for i in range(len(values))]
    # JSON object order is not semantic. Sorted serialization puts d10 before
    # d2; an already neutral namespace must survive that order change without
    # being renamed again. Lists still preserve their physical order.
    if set(values) == set(neutral):
        return {value: value for value in values}
    return dict(zip(values, neutral))


class _Transport:
    """Scoped identifier substitution; spelling never selects physical meaning."""

    def __init__(self, document):
        self.basis = _names((b["id"] for b in document["lattice"]["basis"]), "b")
        self.spaces = _names(document["local_spaces"], "h")
        self.parameters = _names(document["instance"].get("parameters", {}), "p")
        self.domains = _names(document["domains"], "d")
        self.fields = _names(document.get("fields", {}), "f")
        self.operators, self.components = {}, {}
        for name, definition in document["local_spaces"].items():
            self.operators[name] = _names(definition["operators"], "o")
            self.components[name] = _names(definition["basis"].get("occupations", []), "c")
        self.members, self.entries, self.values = {}, {}, {}
        for name, definition in document["domains"].items():
            entries = definition.get("patterns", definition.get("records", []))
            self.members[name] = _names(definition["members"], "s")
            self.entries[name] = _names((entry["id"] for entry in entries), "r")
            self.values[name] = _names((key for entry in entries for key in entry.get("values", {})), "v")

    def expression(self, node, *, domain=None, space=None, variable=None):
        def child(value):
            return self.expression(value, domain=domain, space=space, variable=variable)

        if type(node) is int:
            return node
        if isinstance(node, (Decimal, float)):
            # Match the interpreter's exact written-decimal semantics. Do not
            # round Decimal through float merely to make it JSON serializable.
            return {"rational": list(Decimal(str(node)).as_integer_ratio())}
        op, arg = next(iter(node.items()))
        if op == "parameter":
            value = self.parameters[arg]
        elif op == "variable":
            require(arg == variable, "unbound occupation state during transport")
            value = "q0"
        elif op == "occupation":
            value = [child(arg[0]), self.components[space][arg[1]]]
        elif op == "shift":
            value = {"state": child(arg["state"]), "component": self.components[space][arg["component"]], "by": arg["by"]}
        elif op == "transitions":
            value = [{"state": child(t["state"]), "amplitude": child(t["amplitude"])} for t in arg]
        elif op == "position":
            value = [self.members[domain][arg[0]], arg[1], arg[2]]
        elif op == "value":
            value = self.values[domain][arg]
        elif op == "field":
            value = [self.fields[arg[0]], *(self.members[domain][m] for m in arg[1:])]
        elif op in ("rational", "extent", "anchor"):
            value = list(arg) if isinstance(arg, list) else arg
        elif op in ("add", "multiply", "complex", "equal", "ge", "gt", "if"):
            value = [child(x) for x in arg]
        elif op in ("sqrt", "conjugate", "phase_pi", "not"):
            value = child(arg)
        else:
            raise DefinitionError("unsupported expression during numerical input transport")
        return {op: value}

    def matrix(self, rows):
        return [[self.expression(x) for x in row] for row in rows]

    def operator(self, node, space):
        op, arg = next(iter(node.items()))
        if op == "operator":
            value = self.operators[space][arg]
        elif op == "scale":
            value = [self.expression(arg[0]), self.operator(arg[1], space)]
        elif op in ("product", "sum"):
            value = [self.operator(x, space) for x in arg]
        elif op == "adjoint":
            value = self.operator(arg, space)
        else:
            raise DefinitionError("unsupported operator during numerical input transport")
        return {op: value}

    def local_space(self, name, definition):
        basis = definition["basis"]
        result = {"basis": {"occupations": list(self.components[name].values())} if "occupations" in basis else
                  {"states": list(range(len(basis["states"])))}, "operators": {}}
        if "parity" in definition:
            result["parity"] = list(definition["parity"])
        for operator, body in definition["operators"].items():
            kind, value = next(iter(body.items()))
            if kind == "matrix":
                transferred = self.matrix(value)
            elif kind == "expression":
                transferred = self.operator(value, name)
            elif kind == "basis_action":
                transferred = {"argument": "q0", "result": self.expression(
                    value["result"], space=name, variable=value["argument"])}
            else:
                raise DefinitionError("unsupported local definition during numerical input transport")
            result["operators"][self.operators[name][operator]] = {kind: transferred}
        return result

    def factor(self, value):
        return [list(value[0]), self.basis[value[1]]]

    def domain(self, name, definition):
        kind = "patterns" if "patterns" in definition else "records"
        coordinate = "offset" if kind == "patterns" else "cell"
        result = {"members": list(self.members[name].values()), kind: []}
        for entry in definition[kind]:
            item = {"id": self.entries[name][entry["id"]], "members": {
                self.members[name][slot]: {"basis": self.basis[member["basis"]], coordinate: list(member[coordinate])}
                for slot, member in entry["members"].items()}}
            if "values" in entry:
                item["values"] = {self.values[name][key]: self.expression(value) for key, value in entry["values"].items()}
            result[kind].append(item)
        if "anchors" in definition:
            result["anchors"] = [list(cell) for cell in definition["anchors"]]
        if "outside" in definition:
            result["outside"] = definition["outside"]
        return result

    def field_key(self, value, definition, domains):
        kind = definition["kind"]
        if kind == "factor":
            return self.factor(value)
        domain = definition["domain"]
        if kind == "occurrence" and "patterns" in domains[domain]:
            return [self.entries[domain][value[0]], list(value[1])]
        return self.entries[domain][value]


def prepare_numerical_input(document):
    """Return a validated v2 physical view with scoped neutral identifiers.

    Ordered factors, local states/components, operator products and coupling
    occurrences keep their order. Parameters and geometry remain editable v2
    definitions. Unit labels become E0/a0 aliases for the same original units;
    no scale conversion occurs. Retain the source privately to interpret names
    and units in returned observations. This is not Hamiltonian canonicalization
    and cannot prevent recognition or information encoded in physical data.

    Call this before any blind session: source-validation exceptions may name
    original identifiers. Only the return value and views rendered from it may
    cross this boundary, never the source, source path or proposal envelope.
    """
    _, _, result = _prepare(document)
    return result


def prepare_numerical_study(document, conditions):
    """Transfer H and its physical charge restrictions using one name mapping.

    Returns ordinary ``model`` and ``physical_conditions`` JSON values. There
    is no solver plan, session identity, target answer or inferred restriction.
    Supply {'charges': []} explicitly when no physical sector is imposed.
    A separate general research question need not repeat parameter/operator
    definitions. Render condition text from these returned values, not from
    pre-transport free text containing the original names.
    """
    model, names, result = _prepare(document)
    validate_conditions(model, conditions)
    mapped = {'charges': []}
    for condition in conditions['charges']:
        domain = condition.get('domain')
        terms = ([[names.spaces[space], names.operators[space][operator], names.members[domain][member]]
                  for space, operator, member in condition['sum']] if domain is not None else
                 {names.spaces[space]: names.operators[space][operator]
                  for space, operator in condition['sum'].items()})
        mapped['charges'].append({'sum': terms, 'value': names.expression(condition['value'], domain=domain),
            **({'domain': names.domains[domain]} if domain is not None else {}),
            **({'modulus': condition['modulus']} if 'modulus' in condition else {})})
    return {'model': result, 'physical_conditions': mapped}


def _prepare(document):
    require(isinstance(document, dict) and document.get("format") == FORMAT,
            "numerical input requires lattice-model@v2")
    require(set(document) <= {"format", "units", "lattice", "local_spaces", "assignment", "domains", "terms",
                              "instance", "id", "source_map", "reference_order", "boundary", "fields", "conditions"},
            "unknown numerical input source fields")
    model = interpret(document)
    source = model.document
    names = _Transport(source)
    lattice = source["lattice"]
    result = {"format": FORMAT, "units": {"energy": "E0", "length": "a0"},
              "lattice": {"vectors": names.matrix(lattice["vectors"]), "basis": [
                  {"id": names.basis[b["id"]], "position": [names.expression(x) for x in b["position"]]}
                  for b in lattice["basis"]]},
              "local_spaces": {names.spaces[name]: names.local_space(name, value) for name, value in source["local_spaces"].items()},
              "domains": {names.domains[name]: names.domain(name, value) for name, value in source["domains"].items()},
              "terms": [], "instance": {"shape": list(source["instance"]["shape"]), "periodic": list(source["instance"]["periodic"])}}
    if "origin" in lattice:
        result["lattice"]["origin"] = [names.expression(x) for x in lattice["origin"]]
    assignment = source["assignment"]
    result["assignment"] = ({names.basis[b]: names.spaces[h] for b, h in assignment.items()} if isinstance(assignment, dict) else
                            [{"factor": names.factor(row["factor"]), "space": names.spaces[row["space"]]} for row in assignment])
    if "reference_order" in source:
        result["reference_order"] = {"axes": list(source["reference_order"]["axes"]),
                                     "basis": [names.basis[b] for b in source["reference_order"]["basis"]]}
    if "boundary" in source:
        result["boundary"] = {names.spaces[name]: [
            {"unitary": names.matrix(c["unitary"])} if "unitary" in c else
            {"occupation_phases_pi": [names.expression(x) for x in c["occupation_phases_pi"]]}
            for c in cycles] for name, cycles in source["boundary"].items()}
    if "conditions" in source:
        result["conditions"] = [names.expression(c) for c in source["conditions"]]
    if "parameters" in source["instance"]:
        result["instance"]["parameters"] = {names.parameters[name]: names.expression(value)
                                               for name, value in source["instance"]["parameters"].items()}
    if "fields" in source:
        result["fields"] = {names.fields[name]: {"kind": value["kind"], **(
            {"domain": names.domains[value["domain"]]} if "domain" in value else {})}
            for name, value in source["fields"].items()}
    if "fields" in source["instance"]:
        result["instance"]["fields"] = {names.fields[name]: [
            {"key": names.field_key(row["key"], source["fields"][name], source["domains"]),
             "value": names.expression(row["value"])} for row in rows]
            for name, rows in source["instance"]["fields"].items()}
    for i, term in enumerate(source["terms"]):
        domain = term["domain"]
        item = {"id": f"t{i}", "domain": names.domains[domain], "coefficient": names.expression(term["coefficient"], domain=domain),
                "operators": [[names.spaces[h], names.operators[h][o], names.members[domain][s]] for h, o, s in term["operators"]]}
        if "hc" in term:
            item["hc"] = term["hc"]
        result["terms"].append(item)
    interpret(result)
    return model, names, result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--output", type=Path, help="Fresh output file; default stdout. Run on the trusted handoff side.")
    parser.add_argument("--render", action="store_true", help="Render only the transferred physical definition as Markdown.")
    parser.add_argument("--conditions", type=Path,
                        help="Physical charge conditions; transfer jointly with H, without a solver plan.")
    args = parser.parse_args(argv)
    try:
        document = (prepare_numerical_input(load(args.input)) if args.conditions is None else
                    prepare_numerical_study(load(args.input), load(args.conditions)))
        if args.render:
            model = interpret(document if args.conditions is None else document['model'])
            text = render(model, resolved=True)
            if args.conditions is not None:
                text += '\n' + describe_conditions(model, document['physical_conditions']) + '\n'
        else:
            text = json.dumps(document, indent=2, allow_nan=False) + "\n"
        if args.output is None:
            print(text, end="")
        else:
            with args.output.open("x", encoding="utf-8") as stream:
                stream.write(text)
    except (DefinitionError, KeyError, TypeError, IndexError, ValueError, OSError) as error:
        parser.exit(2, f"Numerical input preparation failed: {error}\n")


if __name__ == "__main__":
    main()
