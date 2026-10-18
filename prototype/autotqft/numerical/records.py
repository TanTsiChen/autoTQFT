"""Explicit JSON values for small numerical observations and diagnostics.

This is an output conversion, not state storage, input validation or a
convergence check. Native numerical operations keep their original returns.
"""

from collections.abc import Mapping
import math

import numpy as np


def json_values(value):
    """Return plain values accepted by json.dumps(..., allow_nan=False).

    Complex numbers become {"real": ..., "imag": ...}; arrays and tuples
    become lists. Nonfinite diagnostics become the explicit strings "NaN",
    "Infinity" and "-Infinity", never zero or a missing value. Finite numbers
    are preserved without rounding. Inputs are not modified.

    Use this for selected small result records, not wavefunctions or native
    MPS/MPO objects. Unsupported objects and non-string mapping keys raise
    TypeError; no repr fallback or implicit key conversion hides information.
    This representation describes observations, not an archive round-trip
    codec or a qualification of their scientific validity.
    """
    if isinstance(value, np.ndarray):
        return json_values(value.tolist())
    if isinstance(value, np.generic):
        scalar = value.item()
        if isinstance(scalar, np.generic):
            raise TypeError(f"Unsupported diagnostic scalar: {type(value).__name__}")
        return json_values(scalar)
    if isinstance(value, Mapping):
        if any(not isinstance(key, str) for key in value):
            raise TypeError("Diagnostic record keys must be strings.")
        return {key: json_values(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [json_values(item) for item in value]
    if value is None or isinstance(value, (str, bool, int)):
        return value
    if isinstance(value, float):
        if math.isfinite(value):
            return value
        return "NaN" if math.isnan(value) else ("Infinity" if value > 0 else "-Infinity")
    if isinstance(value, complex):
        return {"real": json_values(value.real), "imag": json_values(value.imag)}
    raise TypeError(f"Unsupported diagnostic value: {type(value).__name__}")
