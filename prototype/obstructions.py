"""Target-scoped cheap obstructions to categorification (prototype).

Phase-1 cheap tier of the certificate cascade (ADR 0006): rigorous NECESSARY
conditions that rule out a braided (hence modular) categorification of a fusion
ring WITHOUT the expensive pentagon/hexagon solve. A failed condition is a cheap
non-existence certificate; passing every condition is NOT existence -- only the
absence of a cheap obstruction.

The explicit ``fusion`` target uses only conditions necessary for any fusion
categorification. Commutativity is retained as a diagnostic, not a fusion
obstruction. Every result names its target; the original default is braided.

Each condition records its trust basis (the theorem it rests on), per ADR 0006 §3:
a structural condition we prove directly is more self-contained than one resting
on a cited theorem.

Outcomes:
  OBSTRUCTED           -- a necessary condition fails: no braided/modular
                          categorification exists (cheap certificate).
  NO_CHEAP_OBSTRUCTION -- every cheap condition passes (not a proof of existence).
  UNRESOLVED           -- a condition could not be decided within budget.
  INPUT_INVALID / INPUT_INCOMPLETE -- not a valid based ring.
"""
import sympy

import verify_based_ring as VBR
import numberfield as NF

PROFILE = "CheapObstructions@v0-draft"

# scientific-ref: Ostrik_FPdim_d_number@arxiv_0810_3242v2
D_NUMBER_TRUST_BASIS = (
    "Ostrik, arXiv:0810.3242v2, Corollary 1.3 "
    "(d-number criterion: Section 2.3, Lemma 2.7)")

OBSTRUCTED = "OBSTRUCTED"
NO_CHEAP_OBSTRUCTION = "NO_CHEAP_OBSTRUCTION"
UNRESOLVED = "UNRESOLVED"
INPUT_INVALID = "INPUT_INVALID"
INPUT_INCOMPLETE = "INPUT_INCOMPLETE"
TARGETS = ("fusion", "braided", "modular")


def _res(outcome, detail, conditions, target):
    return {"outcome": outcome, "profile": PROFILE, "detail": detail,
            "conditions": conditions, "target": target}


def _quantum_dims(labels, unit, Nc):
    """Frobenius-Perron dimensions, normalised d_unit = 1.

    d_a is the Perron eigenvalue of the fusion matrix N_a -- computed as the largest real root of
    N_a's INTEGER characteristic polynomial, represented as a `CRootOf` (an implicit root of an
    integer polynomial).  This is exact AND, unlike `sympy.eigenvects` (which expands the roots of
    a degree>=3 characteristic polynomial into nested radicals), it keeps every downstream zero/sign
    test cheap: `minimal_polynomial` of a CRootOf composite is a resultant of integer polynomials,
    not an attempt to un-nest cube roots -- so the whole pipeline works in any-degree number fields,
    not just quadratic ones.  (Perron-Frobenius: an irreducible non-negative N_a has a real, positive,
    strictly-largest eigenvalue, so `max(real_roots)` is the FP-dimension; N_unit = I gives d_unit = 1.)
    """
    n = len(labels)
    lam = sympy.Symbol("_fp_lam")
    dims = {}
    for a in labels:
        Na = sympy.zeros(n, n)
        for j, b in enumerate(labels):
            for k, c in enumerate(labels):
                Na[j, k] += Nc(a, b, c)                   # (N_a)_{b,c} = N^c_{a,b}
        try:
            roots = sympy.real_roots(sympy.Poly(Na.charpoly(lam).as_expr(), lam))
        except (sympy.PolynomialError, NotImplementedError):
            return None
        if not roots:
            return None                                   # no real (Perron) eigenvalue -> not a valid d
        dims[a] = max(roots)                              # Perron root: real, positive, largest
    d_unit = dims[unit]
    return {lab: dims[lab] / d_unit for lab in labels}    # d_unit = 1 (N_unit = I) -> already normalised


def _minpoly(x, t):
    """The exact minimal polynomial.

    Failure remains undecided. A heuristic reconstruction such as ``nsimplify``
    may propose a polynomial for later exact verification, but it may not enter
    a d-number obstruction that supports a non-existence claim.
    """
    return sympy.minimal_polynomial(x, t)


def _is_algebraic_integer(x):
    """Three-valued algebraic-integrality predicate."""
    t = sympy.Symbol("t")
    cs = sympy.Poly(_minpoly(x, t), t).all_coeffs()
    if cs[0] != 1 or any(c.is_integer is False for c in cs):
        return False
    if any(c.is_integer is None for c in cs):
        return None
    return True


def _d_number_decision(x):
    """Return an exact d-number decision and its arithmetic certificate.

    If the minimal polynomial is

        p(t) = t**n + a_1*t**(n-1) + ... + a_n,

    Lemma 2.7(v) of arXiv:0810.3242v2 says that ``x`` is a d-number iff
    ``a_n**i`` divides ``a_i**n`` for every ``i=1,...,n``.  This is
    equivalent to the quotient-of-conjugates condition in Lemma 2.7(ii), but
    avoids constructing and factoring a new minimal polynomial for every
    quotient ``x / sigma(x)``.  Corollary 1.3 proves that FPdim(C) has this
    property for every fusion category.  A missing algebraic-integer premise
    or failed exact algebraic operation is unresolved, never a refutation.
    """
    try:
        t = sympy.Symbol("t")
        polynomial = sympy.Poly(_minpoly(x, t), t)
        coefficients = polynomial.all_coeffs()
        degree = polynomial.degree()
        if degree < 1 or coefficients[0] != 1:
            return None, None
        if any(coefficient.is_integer is False for coefficient in coefficients):
            return None, None
        if any(coefficient.is_integer is None for coefficient in coefficients):
            return None, None
        exact_coefficients = [int(coefficient) for coefficient in coefficients]
        constant = exact_coefficients[-1]
        if constant == 0:
            # FPdim is strictly positive, so this branch is outside the caller's
            # scientific domain.  Keep the generic helper three-valued rather
            # than assigning a quotient-of-zero convention.
            return None, None
        checks = []
        for index, coefficient in enumerate(exact_coefficients[1:], 1):
            coefficient_power = coefficient ** degree
            constant_power = abs(constant ** index)
            checks.append({
                "index": index,
                "coefficient": coefficient,
                "coefficient_power": coefficient_power,
                "constant_power": constant_power,
                "divisible": coefficient_power % constant_power == 0,
            })
        certificate = {
            "criterion": "Ostrik-arXiv-0810.3242v2-Lemma-2.7(v)",
            "degree": degree,
            "minimal_polynomial_coefficients": exact_coefficients,
            "coefficient_divisibility_checks": checks,
        }
        return all(check["divisible"] for check in checks), certificate
    except Exception:                                  # noqa: BLE001
        return None, None


def _is_d_number(x):
    """Return only the three-valued result of :func:`_d_number_decision`."""
    return _d_number_decision(x)[0]


def _fp_global_dimension(labels, unit, coefficient):
    dimensions = _quantum_dims(labels, unit, coefficient)
    if dimensions is None:
        return None
    return sympy.simplify(sum(
        (dimensions[label] ** 2 for label in labels),
        sympy.Integer(0)))


def frobenius_perron_global_dimension(spec):
    """Return the exact FP global dimension of a proved based-ring spec.

    This is the shared bridge used by certificate consumers.  It deliberately
    reruns the exact based-ring checker before exposing the algebraic number;
    an invalid or incomplete presentation cannot be used to bind a retained
    d-number certificate.  Failure to construct the Perron data remains
    ``None`` and is not a negative verdict.
    """
    verdict = VBR.check(spec)
    if verdict["outcome"] != VBR.PROVED:
        raise ValueError(
            "FP global dimension requires an exact proved based ring")
    labels = spec["basis_labels"]
    unit = spec["unit_label"]
    fusion = {
        (row["a"], row["b"], row["c"]): row["n"]
        for row in spec["fusion_coefficients"]
    }

    def coefficient(a, b, c):
        return fusion.get((a, b, c), 0)

    return _fp_global_dimension(labels, unit, coefficient)


def validate_d_number_certificate(x, certificate):
    """Replay an exact coefficient-divisibility certificate for ``x``.

    A certificate is not trusted merely because its arithmetic rows divide.
    This routine first recomputes the exact minimal polynomial of the supplied
    algebraic number and requires byte-for-value equality with the retained
    coefficients.  It then reconstructs every Lemma 2.7(v) power and
    divisibility result.  Malformed, non-integral, or unbound evidence is
    rejected; the returned boolean is the replayed d-number decision.

    This is a deterministic replay of the same exact implementation, not an
    independent second algebra system.  A later claim that uses a negative to
    skip a solver must bind this replay and whatever independent assurance its
    claim profile requires.
    """
    if not isinstance(certificate, dict) or set(certificate) != {
            "criterion", "degree", "minimal_polynomial_coefficients",
            "coefficient_divisibility_checks"}:
        raise ValueError("d-number certificate has the wrong shape")
    if certificate["criterion"] != \
            "Ostrik-arXiv-0810.3242v2-Lemma-2.7(v)":
        raise ValueError("d-number certificate uses the wrong criterion")
    degree = certificate["degree"]
    if isinstance(degree, bool) or not isinstance(degree, int) or degree < 1:
        raise ValueError("d-number certificate degree is invalid")
    coefficients = certificate["minimal_polynomial_coefficients"]
    if (
            not isinstance(coefficients, list) or
            len(coefficients) != degree + 1 or
            any(isinstance(value, bool) or not isinstance(value, int)
                for value in coefficients) or
            coefficients[0] != 1 or coefficients[-1] == 0):
        raise ValueError("d-number certificate coefficients are invalid")
    try:
        t = sympy.Symbol("t")
        replayed_polynomial = sympy.Poly(_minpoly(x, t), t)
        replayed_coefficients = [
            int(coefficient)
            for coefficient in replayed_polynomial.all_coeffs()]
    except Exception as exc:  # noqa: BLE001
        raise ValueError(
            "d-number certificate minimal polynomial could not be replayed") \
            from exc
    if (
            replayed_polynomial.degree() != degree or
            replayed_coefficients != coefficients):
        raise ValueError(
            "d-number certificate is not bound to the supplied algebraic number")
    constant = coefficients[-1]
    expected_checks = []
    for index, coefficient in enumerate(coefficients[1:], 1):
        coefficient_power = coefficient ** degree
        constant_power = abs(constant ** index)
        expected_checks.append({
            "index": index,
            "coefficient": coefficient,
            "coefficient_power": coefficient_power,
            "constant_power": constant_power,
            "divisible": coefficient_power % constant_power == 0,
        })
    if certificate["coefficient_divisibility_checks"] != expected_checks:
        raise ValueError("d-number certificate arithmetic replay differs")
    return all(check["divisible"] for check in expected_checks)


def check(spec, *, target="braided"):
    """Keep both diagnostics; only target-necessary conditions can obstruct.

    The default retains the original braided question. In particular, a
    noncommutative fusion ring is not obstructed for the fusion target.
    """
    if target not in TARGETS:
        raise ValueError("unknown categorification target")
    br = VBR.check(spec)
    if br["outcome"] in (VBR.INPUT_INVALID, VBR.INPUT_INCOMPLETE):
        return _res(br["outcome"], "not a valid based ring: " + br["detail"], [], target)
    if br["outcome"] == VBR.DISPROVED:
        return _res(INPUT_INVALID, "not a valid based ring: " + br["detail"], [], target)

    labels = spec["basis_labels"]
    unit = spec["unit_label"]
    N = {(e["a"], e["b"], e["c"]): e["n"] for e in spec["fusion_coefficients"]}

    def Nc(a, b, c):
        return N.get((a, b, c), 0)

    conditions = []

    # (1) commutative fusion -- structural, proved directly (self-contained).
    #     A braided category has a commutative Grothendieck ring: a⊗b ≅ b⊗a.
    witness = None
    for a in labels:
        for b in labels:
            for c in labels:
                if Nc(a, b, c) != Nc(b, a, c):
                    witness = "N[%s,%s,%s]=%d != N[%s,%s,%s]=%d" % (
                        a, b, c, Nc(a, b, c), b, a, c, Nc(b, a, c))
                    break
            if witness:
                break
    conditions.append({
        "name": "commutative_fusion",
        "passed": witness is None,
        "necessary_for": "braided/modular categorification",
        "trust_basis": "direct (braided => commutative Grothendieck ring)",
        "witness": witness,
    })

    # (2) FPdim(C) is a d-number -- Ostrik, Corollary 1.3.  The exact
    # quotient-of-conjugates test is the equivalent criterion in Lemma 2.7.
    FPdim = _fp_global_dimension(labels, unit, Nc)
    if FPdim is None:
        conditions.append({"name": "fpdim_is_d_number", "passed": None,
                           "necessary_for": "any categorification",
                           "trust_basis": D_NUMBER_TRUST_BASIS,
                           "witness": "no positive Perron eigenvector"})
    else:
        dn, certificate = _d_number_decision(FPdim)
        conditions.append({"name": "fpdim_is_d_number", "passed": dn,
                           "necessary_for": "any categorification",
                           "trust_basis": D_NUMBER_TRUST_BASIS,
                           "witness": None if dn is not False else "FPdim=%s is not a d-number" % FPdim,
                           "fpdim": str(FPdim),
                           "certificate": certificate})

    required = conditions[1:] if target == "fusion" else conditions
    failed = [c for c in required if c["passed"] is False]
    if failed:
        return _res(OBSTRUCTED,
                    "no " + target + " categorification: " + failed[0]["name"] + " fails",
                    conditions, target)
    if any(c["passed"] is None for c in required):
        return _res(UNRESOLVED, "a cheap condition could not be decided", conditions, target)
    return _res(NO_CHEAP_OBSTRUCTION, "no cheap obstruction found (not a proof of existence)",
                conditions, target)
