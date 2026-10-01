"""Small closed arithmetic vocabulary used by lattice definitions.

No expression strings, Python evaluation, model-name dispatch or scientific
acceptance predicates are involved. JSON decimals mean the written decimal.
"""

from __future__ import annotations

from decimal import Decimal
import json
import math
from pathlib import Path

import sympy as sp


class DefinitionError(ValueError):
    """A definition is missing, inconsistent or outside this interpreter."""


def require(condition, message):
    if not condition:
        raise DefinitionError(message)


def object_keys(value, required=(), optional=(), where="object"):
    require(isinstance(value, dict), f"{where}: expected an object")
    require(set(required) <= set(value), f"{where}: missing {set(required)-set(value)}")
    require(set(value) <= set(required) | set(optional),
            f"{where}: unknown fields {set(value)-set(required)-set(optional)}")


def key(value):
    """A structured key preserves types and never interprets its spelling."""
    if isinstance(value, list):
        return tuple(key(x) for x in value)
    require(type(value) in (str, int), "key: expected a string, integer or list")
    return value


def loads(text):
    """Decode exact decimal expressions, including an already bound payload."""
    def pairs(items):
        result = {}
        for name, value in items:
            require(name not in result, f"duplicate JSON key: {name}")
            result[name] = value
        return result

    def nonfinite(value):
        raise DefinitionError(f"nonfinite JSON number: {value}")

    return json.loads(text, parse_float=Decimal,
                      parse_constant=nonfinite, object_pairs_hook=pairs)


def load(path):
    return loads(Path(path).read_text())


def scalar(value):
    require(isinstance(value, sp.Expr) and value.is_number is True and
            value.is_finite is True, f"expected a finite scalar, got {value!r}")
    return value


def integer(value, where="integer"):
    value = scalar(value)
    require(value.is_Integer is True, f"{where}: expected an integer")
    return int(value)


def evaluate(node, context=None):
    """Evaluate an already checked expression at a selected binding."""
    ctx = context or {}
    if type(node) is int:
        return sp.Integer(node)
    if isinstance(node, (Decimal, float)):
        require(node.is_finite() if isinstance(node, Decimal) else math.isfinite(node), "nonfinite scalar")
        return sp.Rational(str(node))
    require(isinstance(node, dict) and len(node) == 1, "expected one expression operation")
    op, arg = next(iter(node.items()))
    if op == "parameter":
        return ctx["parameters"][arg]
    if op == "variable":
        return ctx["variables"][arg]
    if op == "occupation":
        return sp.Integer(evaluate(arg[0], ctx)[ctx["components"].index(arg[1])])
    if op == "shift":
        state = list(evaluate(arg["state"], ctx))
        state[ctx["components"].index(arg["component"])] += arg["by"]
        require(all(type(x) is int and x >= 0 for x in state), "negative or noninteger occupation")
        return tuple(state)
    if op == "if":
        condition = evaluate(arg[0], ctx)
        require(type(condition) is bool, "if condition is not Boolean")
        return evaluate(arg[1] if condition else arg[2], ctx)
    if op == "not":
        condition = evaluate(arg, ctx)
        require(type(condition) is bool, "not requires a Boolean")
        return not condition
    if op == "transitions":
        return [(evaluate(t["state"], ctx), scalar(evaluate(t["amplitude"], ctx))) for t in arg]
    if op == "extent":
        return sp.Integer(ctx["shape"][arg])
    if op == "anchor":
        return sp.Integer(ctx["record"]["anchor"][arg])
    if op == "value":
        return evaluate(ctx["record"]["values"][arg], {"parameters": ctx["parameters"]})
    if op == "position":
        member, axis, lift = arg
        return ctx["record"]["members"][member][lift + "_position"][axis]
    if op == "field":
        name, *members = arg
        field = ctx["fields"][name]
        record = ctx["record"]
        if field["kind"] == "factor":
            field_key = record["members"][members[0]]["factor"]
        else:
            require(field["domain"] == ctx["domain"], f"field {name}: wrong domain")
            field_key = record["pattern"] if field["kind"] == "pattern" else record["key"]
        return field["values"][field_key]
    if op == "rational":
        return sp.Rational(*arg)
    if op in ("add", "multiply"):
        values = [scalar(evaluate(x, ctx)) for x in arg]
        return sum(values, sp.Integer(0)) if op == "add" else sp.prod(values)
    if op in ("equal", "ge", "gt"):
        a, b = [scalar(evaluate(x, ctx)) for x in arg]
        if op == "equal":
            difference = sp.simplify(a-b)
            require(difference.is_zero is not None, "unresolved exact equality")
            return bool(difference.is_zero)
        require(a.is_real is True and b.is_real is True, "comparison requires real values")
        result = (a >= b) if op == "ge" else (a > b)
        require(result in (sp.true, sp.false), "unresolved comparison")
        return result is sp.true
    if op == "complex":
        a, b = [scalar(evaluate(x, ctx)) for x in arg]
        require(a.is_real is True and b.is_real is True, "complex parts must be real")
        return a + sp.I*b
    value = scalar(evaluate(arg, ctx))
    if op == "sqrt":
        require(value.is_nonnegative is True, "sqrt requires a nonnegative real value")
        return sp.sqrt(value)
    if op == "conjugate":
        return sp.conjugate(value)
    if op == "phase_pi":
        require(value.is_Rational, "phase_pi requires a rational multiple of pi")
        return sp.exp(sp.I*sp.pi*value)
    raise DefinitionError(f"unsupported operation: {op}")


def check(node, *, parameters=(), members=(), values=(), fields=None,
          components=(), variables=(), dimension=0, anchored=False, domain=None):
    """Check references and both conditional branches before any evaluation."""
    options = dict(parameters=parameters, members=members, values=values,
                   fields=fields or {}, components=components,
                   variables=variables, dimension=dimension, anchored=anchored, domain=domain)

    def child(x):
        return check(x, **options)

    def numbers(args, count=None):
        require(isinstance(args, list) and (count is None or len(args) == count), "wrong arity")
        require(all(child(x) == "scalar" for x in args), "expected scalar operands")

    if type(node) is int or isinstance(node, (Decimal, float)):
        scalar(evaluate(node))
        return "scalar"
    require(isinstance(node, dict) and len(node) == 1, "expected one expression operation")
    op, arg = next(iter(node.items()))
    if op == "parameter":
        require(isinstance(arg, str) and arg in parameters, f"undefined parameter: {arg}")
    elif op == "variable":
        require(isinstance(arg, str) and arg in variables, f"unbound state: {arg}")
        return "state"
    elif op == "occupation":
        require(isinstance(arg, list) and len(arg) == 2, "occupation arity")
        require(child(arg[0]) == "state" and arg[1] in components, "unknown occupation component")
    elif op == "shift":
        object_keys(arg, ("state", "component", "by"), where="shift")
        require(child(arg["state"]) == "state" and arg["component"] in components and
                type(arg["by"]) is int, "invalid occupation shift")
        return "state"
    elif op == "transitions":
        require(isinstance(arg, list), "transitions must be a list")
        for transition in arg:
            object_keys(transition, ("state", "amplitude"), where="transition")
            require(child(transition["state"]) == "state" and
                    child(transition["amplitude"]) == "scalar", "invalid transition")
        return "transitions"
    elif op == "if":
        require(isinstance(arg, list) and len(arg) == 3, "if arity")
        require(child(arg[0]) == "boolean", "if condition must be Boolean")
        yes, no = child(arg[1]), child(arg[2])
        require(yes == no, "if branches have different types")
        return yes
    elif op == "not":
        require(child(arg) == "boolean", "not requires a Boolean")
        return "boolean"
    elif op in ("extent", "anchor"):
        require(type(arg) is int and 0 <= arg < dimension, "invalid cell axis")
        require(op != "anchor" or anchored, "anchor outside a translated domain")
    elif op == "position":
        require(isinstance(arg, list) and len(arg) == 3 and arg[0] in members and
                type(arg[1]) is int and 0 <= arg[1] < dimension and
                arg[2] in ("raw", "representative"), "invalid position expression")
    elif op == "value":
        require(isinstance(arg, str) and arg in values, f"undefined record value: {arg}")
    elif op == "field":
        require(isinstance(arg, list) and 1 <= len(arg) <= 2 and
                all(isinstance(x, str) for x in arg) and arg[0] in options["fields"],
                "undefined field or wrong field arity")
        field = options["fields"][arg[0]]
        require((len(arg) == 2 and arg[1] in members) if field["kind"] == "factor" else
                len(arg) == 1, "field key binding mismatch")
        require(field["kind"] == "factor" or field["domain"] == domain, "field belongs to a different domain")
    elif op == "rational":
        require(isinstance(arg, list) and len(arg) == 2 and
                all(type(x) is int for x in arg) and arg[1] > 0, "invalid rational")
    elif op in ("add", "multiply", "complex", "equal", "ge", "gt"):
        numbers(arg, None if op in ("add", "multiply") else 2)
        if op in ("equal", "ge", "gt"):
            return "boolean"
    elif op in ("sqrt", "conjugate", "phase_pi"):
        require(child(arg) == "scalar", f"{op} requires a scalar")
    else:
        raise DefinitionError(f"unsupported operation: {op}")
    return "scalar"


def constant(node):
    require(check(node) == "scalar", "expected a scalar constant")
    return scalar(evaluate(node))
