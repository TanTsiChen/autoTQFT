"""Structured finite symbolic requests to the selected confined Julia kernel.

Python retains conversion, process accounting and exact source bytes. Scalar
arithmetic and finite-operator decisions belong to the Julia kernel. Display
formulas are never read as executable expressions.
"""

from pathlib import Path
import json

import sympy as sp

from autotqft.backends.julia_process import isolated_julia


def scalar_expression(value):
    """Encode an already exact lattice scalar, never an expression string."""
    if isinstance(value, bool) or not isinstance(value, (int, sp.Expr)):
        raise ValueError("Expected an exact scalar object.")
    value = sp.expand(value)
    if value.is_Rational:
        return {"rational": [str(value.p), str(value.q)]}
    if value == sp.I:
        return {"constant": "i"}
    if value == sp.sqrt(2):
        return {"constant": "sqrt2"}
    if value.is_Symbol:
        return {"symbol": str(value)}
    if value.is_Add or value.is_Mul:
        return {"add" if value.is_Add else "mul": [scalar_expression(x) for x in value.args]}
    if value.is_Pow and value.exp.is_Integer:
        return {"pow": [scalar_expression(value.base), int(value.exp)]}
    if not value.free_symbols and not value.has(sp.Float):
        # Equal exact constants may have different physical AST spellings,
        # e.g. exp(i*pi/4) and (1+i)*sqrt(2)/2. Establish field membership
        # before encoding coordinates; numerical approximation is not a cast.
        try:
            coordinates = list(reversed(sp.to_number_field(value, (1+sp.I)*sp.sqrt(2)/2).coeffs()))
        except (sp.polys.polyerrors.IsomorphismFailed, sp.polys.polyerrors.NotAlgebraic):
            pass
        else:
            return {"algebraic": [scalar_expression(c) for c in coordinates + [sp.S.Zero]*(4-len(coordinates))]}
    raise ValueError("Scalar is outside rational functions over Q(zeta8).")


def read_scalar(node, parameters=None):
    """Read the closed interchange grammar for comparisons and readable views.

    This reader supplies no zero-test or parameter-coverage authority. The
    caller must retain the kernel's original nonzero and branch conditions.
    """
    parameters = {} if parameters is None else parameters
    if type(node) is int:
        return sp.Integer(node)
    if not isinstance(node, dict) or len(node) != 1:
        raise ValueError("Expected one structured scalar operation.")
    op, value = next(iter(node.items()))
    read = lambda x: read_scalar(x, parameters)
    if op == "symbol":
        if not isinstance(value, str) or value not in parameters:
            raise ValueError("Undeclared scalar symbol.")
        selected = parameters[value]
        if type(selected) is int:
            return sp.Integer(selected)
        if not isinstance(selected, sp.Expr) or selected.has(sp.Float):
            raise ValueError("Parameter substitutions must be exact scalar objects, never formula strings.")
        return selected
    if op == "constant":
        if value not in ("i", "sqrt2"):
            raise ValueError("Unsupported algebraic constant.")
        return sp.I if value == "i" else sp.sqrt(2)
    if op == "rational":
        if not isinstance(value, list) or len(value) != 2:
            raise ValueError("A rational has two integer coordinates.")
        for coordinate in value:
            if not (type(coordinate) is int or isinstance(coordinate, str) and
                    coordinate.removeprefix("-").isascii() and coordinate.removeprefix("-").isdigit()):
                raise ValueError("Rational coordinates must be decimal integers.")
        numerator, denominator = map(int, value)
        if not denominator:
            raise ValueError("Zero scalar denominator.")
        return sp.Rational(numerator, denominator)
    if op == "algebraic":
        if not isinstance(value, list) or len(value) != 4:
            raise ValueError("Q(zeta8) has four rational coordinates.")
        coordinates = [read(x) for x in value]
        if not all(c.is_Rational for c in coordinates):
            raise ValueError("Algebraic coordinates must be rational.")
        zeta = (1+sp.I)*sp.sqrt(2)/2
        return sp.expand(sum(c*zeta**j for j, c in enumerate(coordinates)))
    if op == "real_algebraic":
        if not isinstance(value, dict) or set(value) != {"polynomial", "root_index"}:
            raise ValueError("A real algebraic value needs an integer polynomial and a real-root index.")
        coordinates, index = value["polynomial"], value["root_index"]
        if not isinstance(coordinates, list) or len(coordinates) < 3 or type(index) is not int or index < 0:
            raise ValueError("Invalid real algebraic polynomial or root selection.")
        coefficients = [read({"rational": [c, 1]}) for c in coordinates]
        if coefficients[-1] <= 0:
            raise ValueError("The defining polynomial has positive leading coefficient.")
        x = sp.Dummy("x")
        polynomial = sp.Poly.from_list(list(reversed(coefficients)), x, domain=sp.ZZ)
        if polynomial.content() != 1 or not polynomial.is_sqf:
            raise ValueError("The defining polynomial must be primitive and square-free.")
        roots = polynomial.real_roots(radicals=False)
        if index >= len(roots):
            raise ValueError("The selected distinct real root does not exist.")
        return roots[index]
    if op in ("add", "mul"):
        if not isinstance(value, list):
            raise ValueError("Scalar operands must be a list.")
        return sp.Add(*(read(x) for x in value)) if op == "add" else sp.Mul(*(read(x) for x in value))
    if op == "pow":
        if not isinstance(value, list) or len(value) != 2 or type(value[1]) is not int:
            raise ValueError("pow uses [expression,integer].")
        base = read(value[0])
        if base == 0 and value[1] < 0:
            raise ValueError("Zero scalar denominator.")
        return base**value[1]
    if op in ("inv", "conj", "re", "im"):
        x = read(value)
        if op == "inv":
            if x == 0:
                raise ValueError("Zero scalar denominator.")
            return 1/x
        return {"conj": sp.conjugate, "re": sp.re, "im": sp.im}[op](x)
    raise ValueError("Unsupported scalar operation.")


def evaluate(request, *, seconds=120, memory_bytes=2*1024**3, observer=None):
    """Run this reviewed kernel on a structured request and retain its bytes.

    Experimental source uses isolated_julia directly and cannot enter this
    result path by printing a status. Evidence writers bind the returned
    request, kernel, execution and output to the separately supplied claim.
    """
    return _evaluate("symbolic_study_driver.jl", (
        "src/SymbolicScalars.jl", "src/SymbolicParameters.jl", "src/SymbolicOperators.jl", "src/SymbolicPaulis.jl", "src/PauliAlgebra.jl", "src/SymbolicQuadratics.jl"),
        request, seconds=seconds, memory_bytes=memory_bytes, observer=observer)


def pauli_reference(request, *, seconds=30, memory_bytes=2*1024**3, observer=None):
    """Run the shared Pauli kernel for the selected numerical qualification path.

    This returns signed reference characters, not energy intervals or a norm
    bound. Those remain the numerical consumer's separate proposition.
    """
    return _evaluate("pauli_reference_driver.jl", ("src/PauliAlgebra.jl",), request,
                     seconds=seconds, memory_bytes=memory_bytes, observer=observer)


def _evaluate(driver, libraries, request, *, seconds, memory_bytes, observer):
    source = Path(__file__).resolve().parents[2] / "jl"
    inputs = {name: (source / name).read_bytes() for name in libraries}
    inputs["request.json"] = json.dumps(request, sort_keys=True, allow_nan=False).encode()
    execution, files = isolated_julia((source / driver).read_bytes(), inputs,
                                     ["result.json"], seconds=seconds, memory_bytes=memory_bytes, observer=observer)
    return read_result(execution, files), files


def read_result(execution, files):
    """Interpret retained process output without running or qualifying mathematics."""
    if execution["status"] != "completed":
        return {"status": execution["status"], "coverage": "not_established", "execution": execution}
    try:
        result = json.loads(files["output-result.json"])
        if not isinstance(result, dict) or not isinstance(result.get("status"), str):
            raise ValueError("Missing kernel result status.")
    except (ValueError, UnicodeError, KeyError):
        return {"status": "implementation_failure", "coverage": "not_established", "execution": execution,
                "reason": "Malformed output from the selected symbolic kernel."}
    return {**result, "execution": execution}
