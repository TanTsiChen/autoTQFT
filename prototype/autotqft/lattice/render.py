"""Readable views derived from the same definitions used for interpretation."""

import json
import re


def code(value):
    """Keep arbitrary physical labels literal inside Markdown tables."""
    body = str(value).replace("\r", "\\r").replace("\n", "\\n").replace("|", "\\|")
    fence = "`" * (1 + max((len(s) for s in re.findall(r"`+", body)), default=0))
    return fence + " " + body + " " + fence


def expression(node, field_keys=None):
    def show(value):
        return expression(value, field_keys)
    if not isinstance(node, dict):
        return str(node)
    op, arg = next(iter(node.items()))
    if op in ("parameter", "operator", "variable"):
        return arg
    if op in ("add", "multiply", "sum", "product"):
        separator = " + " if op in ("add", "sum") else " * "
        identity = "0" if op in ("add", "sum") else "1"
        return "("+separator.join(show(x) for x in arg)+")" if arg else identity
    if op == "scale":
        return "("+show(arg[0])+" * "+show(arg[1])+")"
    if op == "rational":
        return f"{arg[0]}/{arg[1]}"
    if op == "complex":
        return f"({show(arg[0])} + i*{show(arg[1])})"
    if op in ("sqrt", "conjugate", "adjoint", "phase_pi"):
        return op+"("+show(arg)+")"
    if op in ("equal", "ge", "gt"):
        return show(arg[0])+{"equal": " == ", "ge": " >= ", "gt": " > "}[op]+show(arg[1])
    if op == "field":
        if len(arg) == 2:
            return arg[0]+"[representative_factor("+arg[1]+")]"
        return arg[0]+"["+field_keys[arg[0]]+"]" if field_keys else "field("+repr(arg)+")"
    if op in ("extent", "anchor", "value"):
        return f"{op}[{arg}]"
    if op == "position":
        return f"position({arg[0]}, axis={arg[1]}, {arg[2]})"
    if op == "occupation":
        return show(arg[0])+"["+str(arg[1])+"]"
    if op == "shift":
        return show(arg["state"])+f" + ({arg['by']}) e[{arg['component']}]"
    if op == "if":
        return f"if {show(arg[0])}: {show(arg[1])}; else {show(arg[2])}"
    if op == "not":
        return "not ("+show(arg)+")"
    if op == "transitions":
        return "["+", ".join("("+show(t["state"])+", "+show(t["amplitude"])+")" for t in arg)+"]"
    raise ValueError(f"unsupported rendering operation: {op}")


def render(model, *, resolved=False):
    doc, geometry = model.document, model.geometry
    lines = ["# "+code(doc.get("id", "Lattice definition")), "",
             "Generated from the interpreted structured input. This is an operator definition, not a phase assessment.", "",
             "Input format: "+code(doc["format"])+".", "",
             f"Units: coefficients in {code(doc['units']['energy'])}; positions in {code(doc['units']['length'])}; local matrices dimensionless.", "",
             f"Shape: {code(geometry.shape)}; periodic axes: {code(geometry.periodic)}; factors: {len(geometry.factors)}.", "",
             f"Reference vectors: {code(geometry.vectors)}; origin: {code(geometry.origin)}.", "",
             "| Basis factor | Position within cell | Assigned spaces |", "|---|---|---|"]
    def row(*values):
        lines.append("| "+" | ".join(code(value) for value in values)+" |")
    for name, position in geometry.positions.items():
        assigned = sorted({model.assignment[i] for factor, i in geometry.index.items() if factor[1] == name})
        row(name, position, assigned)
    if isinstance(doc["assignment"], list):
        lines += ["", "| Physical factor | Assigned space |", "|---|---|"]
        for factor, space in zip(geometry.factors, model.assignment):
            row(factor, space)
    lines += ["", "Reference factor order: "+code(geometry.factors)+".", "",
              "Products are written left to right and act rightmost first. An odd local transition uses the parity prefix of earlier factors in the current ket.", "",
              "| Space/operator | Definition in the declared local basis |", "|---|---|"]
    for name, space in model.spaces.items():
        row(name+" basis", f"{space.labels or ('occupations', space.components)}; fermion parity {space.parities or 'identity'}")
        for operator, definition in space.definitions.items():
            if space.dimension:
                meaning = str(space.matrix(operator).tolist())
            elif "expression" in definition:
                meaning = expression(definition["expression"])
            else:
                action = definition["basis_action"]
                meaning = action["argument"]+" -> "+expression(action["result"])
            row(name+"/"+operator, meaning)
    lines += ["", "Patterns use raw cell = anchor + offset; explicit records give raw cells directly. Periodic reduction retains winding and occurrence multiplicity, including coincident endpoint pairs.", "",
              "| Domain/entry | Support definition | Record values |", "|---|---|---|"]
    for name, domain in doc["domains"].items():
        for entry in domain.get("patterns", domain.get("records", [])):
            members = "; ".join(f"{role}: {m['basis']} "+("offset "+str(m["offset"]) if "offset" in m else "cell "+str(m["cell"])) for role, m in entry["members"].items())
            values = "; ".join(k+"="+expression(v) for k, v in entry.get("values", {}).items()) or "none"
            row(name+"/"+entry["id"], members, values)
        bound = model.domains[name]
        enumeration = domain.get("anchors", "all reference cells") if "patterns" in domain else "explicit records"
        row(name+" enumeration", f"{enumeration}; outside {domain.get('outside', 'omit')}", f"{len(bound['records'])} retained; {len(bound['omitted'])} omitted")
    field_keys = {}
    for name, definition in model.fields.items():
        if definition["kind"] == "factor":
            field_keys[name] = "representative factor (cell, basis ID)"
        else:
            domain = definition["domain"]
            key = "pattern ID" if definition["kind"] == "pattern" else ("(pattern ID, anchor)" if model.domains[domain]["anchored"] else "record ID")
            field_keys[name] = domain+": "+key
    lines += ["", "hc adds the conjugated coefficient and the full reversed/adjointed product once. It does not deduplicate bonds or insert a separate reverse pattern. Member names do not define hopping direction.", "",
              "| Contribution | Domain | Coefficient | Ordered local operators | hc | Contributions |", "|---|---|---|---|---|---|"]
    for term in doc["terms"]:
        operators = " * ".join(f"{space}/{operator}@{member}" for space, operator, member in term["operators"]) or "identity"
        count = len(model.domains[term["domain"]]["records"])
        row(term["id"], term["domain"], expression(term["coefficient"], field_keys), operators, term.get("hc", False), str(count)+(f" + {count} adjoints" if term.get("hc", False) else ""))
    lines += ["", "| Parameter | Bound value |", "|---|---|"]
    for name, value in doc["instance"].get("parameters", {}).items():
        row(name, expression(value))
    lines += ["", "| Field | Key definition |", "|---|---|"]
    for name, meaning in field_keys.items():
        row(name, meaning)
    if model.fields:
        lines += ["", "| Field | Physical key | Selected value |", "|---|---|---|"]
        for name, entries in doc["instance"]["fields"].items():
            for item in entries:
                row(name, item["key"], expression(item["value"]))
    lines += ["", "Boundary definitions: "+code(json.dumps(doc.get("boundary", {}), default=str))+"; omitted cycles act identically.", "",
              "Declared family conditions: "+code("; ".join(expression(c) for c in doc.get("conditions", [])) or "none")+".", "",
              f"Resolved contributions before combining equal actions: {len(model.terms)}.", ""]
    if resolved:
        lines += ["## Resolved finite supports", "", "Every retained occurrence and member is shown; omitted occurrences are listed separately.", "",
                  "| Domain | Occurrence key | Member | Raw cell | Representative factor | Winding |", "|---|---|---|---|---|---|"]
        omitted = []
        for name, domain in model.domains.items():
            for record in domain["records"]:
                for member, binding in record["members"].items():
                    row(name, record["key"], member, binding["cell"], binding["factor"], binding["winding"])
            if domain["omitted"]:
                omitted.append("Omitted from "+code(name)+": "+code(domain["omitted"])+".")
        lines += [""]+omitted+["", "## Resolved operator contributions", "",
                  "Coefficients below precede local boundary transport and JW action; those actions are not absorbed into the scalar.", "",
                  "| Source (term, domain, occurrence) | Coefficient | Ordered placements | Generated adjoint |", "|---|---|---|---|"]
        for term in model.terms:
            placements = " * ".join(("adjoint(" if p.adjoint else "")+p.space+"/"+p.operator+(")" if p.adjoint else "")+f"@{geometry.factors[p.factor]}, winding={p.winding}" for p in term.operators) or "identity"
            row(term.source, term.coefficient, placements, term.generated_adjoint)
        lines.append("")
    return "\n".join(lines)
