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

from autotqft.verification import based_ring as VBR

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
    """FPdim from one integer characteristic polynomial of a proved based ring.

    With (N_a)_{b,c}=N^c_{a,b}, reciprocity gives N_a^T=N_{a*}.
    M=sum_a N_a N_a^T has the strictly positive dimension vector as an
    eigenvector with eigenvalue sum_a d_a^2. Diagonal conjugation by that
    vector makes all row sums equal, proving this is the spectral radius
    even when M is reducible. Associativity computes M as multiplication
    by sum_a a a*, avoiding n dense matrix products. See Ostrik Lemma 2.6.

    Both callers first check every based-ring axiom. This computes no
    individual simple dimension and assumes no braided/irreducible profile.
    """
    dual = {a: next(b for b in labels if coefficient(a, b, unit) == 1)
            for a in labels}
    weights = {c: sum(coefficient(a, dual[a], c) for a in labels)
               for c in labels}
    matrix = sympy.Matrix([
        [sum(weights[a] * coefficient(a, b, c) for a in labels if weights[a])
         for c in labels] for b in labels])
    lam = sympy.Symbol("_fp_lam")
    try:
        roots = sympy.real_roots(sympy.Poly(matrix.charpoly(lam).as_expr(), lam))
    except (sympy.PolynomialError, NotImplementedError):
        return None
    return max(roots) if roots else None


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
    """Only target-necessary conditions can obstruct.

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

    if target != "fusion":
        witness = near_group_braiding_obstruction(labels, unit, N)
        if witness is not None:
            ty = witness["noninvertible_multiplicity"] == 0
            conditions.append({
                "name": ("ty_non_elementary_group_has_no_braiding" if ty else
                         "near_group_equal_order_has_no_braiding"),
                "passed": False,
                "necessary_for": "braided/modular categorification over C",
                "trust_basis": ("Siehler, arXiv:math/0011037v1, Theorem 1.2(1)" if ty else
                    "Thornton, arXiv:1102.4640v1, Proposition 1.4 and Theorem 1.5"),
                "witness": witness,
            })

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


def near_group_braiding_obstruction(labels, unit, tensor):
    """Recognize the whole N tensor of a proved based ring, not a family label.

    The caller must first prove every based-ring axiom. None means this one
    obstruction does not apply, not that a braiding exists. The conclusion is
    R-only and never refutes a complete N/F category.
    """
    # scientific-ref: Thornton_braided_neargroup@arxiv_1102_4640v1
    # scientific-ref: Siehler_braided_neargroup_formulas@arxiv_math_0011037v1
    # Symmetric k>0 requires k=n-1; the nonsymmetric list has (n,k)
    # (1,1),(2,1),(3,2). Thus k=n>1 has no braided categorification.
    # For k=0, an abelian TY group must instead have exponent two.
    products = {}
    for (a, b, c), coefficient in tensor.items():
        products.setdefault((a, b), {})[c] = coefficient
    noninvertible = [a for a in labels if not any(
        products.get((a, b)) == {unit: 1} for b in labels)]
    if len(noninvertible) != 1:
        return None
    x = noninvertible[0]
    group = [a for a in labels if a != x]
    n = len(group)
    k = tensor.get((x, x, x), 0)
    square = dict.fromkeys(group, 1)
    if k:
        square[x] = k
    if n <= 1 or unit not in group or k not in (0, n) or products.get((x, x)) != square:
        return None
    for a in group:
        if products.get((a, x)) != {x: 1} or products.get((x, a)) != {x: 1}:
            return None
        for b in group:
            product = products.get((a, b), {})
            if len(product) != 1 or any(c not in group or v != 1 for c,v in product.items()):
                return None
    witness = {"invertible_labels": group, "noninvertible_label": x,
               "group_order": n, "noninvertible_multiplicity": k}
    if k == 0:
        # Keep the cited theorem's abelian premise explicit. A noncommutative
        # N is already rejected for braided targets by the separate condition.
        if any(products[a, b] != products[b, a] for a in group for b in group):
            return None
        nonselfinverse = [a for a in group if products[a, a] != {unit: 1}]
        if not nonselfinverse:
            return None
        witness["nonselfinverse_labels"] = nonselfinverse
    return witness
