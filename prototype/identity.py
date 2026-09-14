"""Object identity at the fusion-ring level (prototype, R3a).

The linchpin primitive (ADR 0007): decide when two based rings are THE SAME
ring. A fusion-ring isomorphism is a unit-preserving bijection of the basis that
preserves every fusion coefficient. This is the coarsest layer of object
identity -- the catalog's join key (dedup, novelty detection) and the foundation
the modular-data refinement (R3b) builds on.

Rigorous in both directions, exactly, in integer arithmetic:
  - an isomorphism is a WITNESS -> the rings ARE the same (verified on every
    fusion coefficient);
  - an exhaustive search finding none is a CERTIFICATE -> the rings are
    DISTINCT (with the cheapest distinguishing invariant: rank, or the canonical
    form).

A fusion-ring isomorphism is only NECESSARY for fusion-category, braided, or
modular equivalence: two rings can be isomorphic while their categorifications
differ. The toric code is the
standard example -- its fusion-ring automorphism group is S_3 (any permutation
of {e, m, f}), but only the Z_2 subgroup that fixes the twists (theta_f = -1
while theta_e = theta_m = 1) lifts to a modular auto-equivalence. R3b refines
this coarse identity with the (S, T, c) data; R3a is the necessary first sieve.

API:
  isomorphisms(specA, specB) -> list of {label: label} bijections ([] if none)
  automorphisms(spec)        -> isomorphisms(spec, spec) (the Aut group)
  canonical_form(spec)       -> (canonical fusion tensor, hashable key string);
                                two rings are isomorphic iff their keys match
  are_isomorphic(specA, specB) -> graded result: SAME (witness) / DISTINCT
                                (certificate) / INPUT_INVALID
"""
import itertools

import sympy

from autotqft.verification import based_ring as VBR
from autotqft.verification import scalar as FC
import verify_modular as MOD
from autotqft.backends import exact_algebraic as NF

PROFILE = "FusionRingIdentity@v0-draft"

SAME = "SAME"
DISTINCT = "DISTINCT"
INPUT_INVALID = "INPUT_INVALID"
MODULAR_DATA_EQUIVALENT = "MODULAR_DATA_EQUIVALENT"
MODULAR_EQUIVALENT = MODULAR_DATA_EQUIVALENT       # source-level compatibility
NOT_PSEUDOUNITARY_MTC = "NOT_PSEUDOUNITARY_MTC"
NOT_UMTC = NOT_PSEUDOUNITARY_MTC                   # source-level compatibility
INDETERMINATE = "INDETERMINATE"


def _parse(spec):
    labels = list(spec["basis_labels"])
    unit = spec["unit_label"]
    N = {(e["a"], e["b"], e["c"]): e["n"] for e in spec["fusion_coefficients"]}
    return labels, unit, N


def _dual(labels, unit, N):
    """Dual read off the fusion: a* is the unique b with N[a,b,1] >= 1."""
    d = {}
    for a in labels:
        for b in labels:
            if N.get((a, b, unit), 0) >= 1:
                d[a] = b
                break
    return d


def _color(labels, unit, N, dual, a):
    """A permutation-invariant fingerprint of object a, for pruning only.

    Every part is invariant under a relabeling sigma (N_{sigma a} =
    P N_a P^{-1}): the unit flag, self-duality, and the multisets of entries,
    row sums and column sums of the fusion matrix N_a. Correctness never rests
    on the colour -- the backtracking search checks fusion exactly -- so a
    coarse colour only costs speed, never soundness.
    """
    entries, rows, cols = [], {}, {}
    for b in labels:
        for c in labels:
            v = N.get((a, b, c), 0)
            entries.append(v)
            rows[b] = rows.get(b, 0) + v
            cols[c] = cols.get(c, 0) + v
    return (a == unit, dual.get(a) == a,
            tuple(sorted(entries)),
            tuple(sorted(rows.values())),
            tuple(sorted(cols.values())))


def _isos(A, B):
    """Every fusion-ring isomorphism A -> B, as a list of {a: b} dicts."""
    la, ua, Na = A
    lb, ub, Nb = B
    if len(la) != len(lb):
        return []
    da, db = _dual(la, ua, Na), _dual(lb, ub, Nb)
    colA = {a: _color(la, ua, Na, da, a) for a in la}
    colB = {b: _color(lb, ub, Nb, db, b) for b in lb}
    if sorted(colA.values()) != sorted(colB.values()):
        return []
    cand = {a: [b for b in lb if colB[b] == colA[a]] for a in la}
    if any(not cand[a] for a in la):
        return []
    order = sorted(la, key=lambda a: len(cand[a]))       # most-constrained first

    out, sigma, used = [], {}, set()

    def consistent(a, ap):
        """Every fully-assigned triple that involves a must match under sigma."""
        m = dict(sigma)
        m[a] = ap
        dom = set(m)
        for x in dom:
            for y in dom:
                for z in dom:
                    if a in (x, y, z):
                        if Na.get((x, y, z), 0) != Nb.get((m[x], m[y], m[z]), 0):
                            return False
        return True

    def bt(i):
        if i == len(order):
            out.append(dict(sigma))
            return
        a = order[i]
        for ap in cand[a]:
            if ap in used or not consistent(a, ap):
                continue
            sigma[a] = ap
            used.add(ap)
            bt(i + 1)
            used.discard(ap)
            del sigma[a]

    bt(0)
    return out


def isomorphisms(specA, specB):
    return _isos(_parse(specA), _parse(specB))


def automorphisms(spec):
    A = _parse(spec)
    return _isos(A, A)


def canonical_form(spec):
    """Canonical fusion tensor and a hashable key, over all relabelings with the
    unit sent to index 0. Two based rings are isomorphic iff their keys match;
    the key is the join primitive for dedup / novelty at the fusion-ring level.

    Exact by brute force over the (rank-1)! non-unit relabelings -- fine for the
    small ranks a prototype handles; a canonical-labeling refinement is future
    work for large rank.
    """
    labels, unit, N = _parse(spec)
    non = [x for x in labels if x != unit]
    best = None
    for perm in itertools.permutations(range(1, len(labels))):
        phi = {unit: 0}
        phi.update(zip(non, perm))
        key = tuple(sorted((phi[a], phi[b], phi[c], n) for (a, b, c), n in N.items()))
        if best is None or key < best:
            best = key
    keystr = "n=%d|" % len(labels) + ";".join("%d,%d,%d:%d" % t for t in best)
    return best, keystr


def are_isomorphic(specA, specB):
    """Graded identity result. Both inputs must be valid based rings."""
    for tag, v in (("A", VBR.check(specA)), ("B", VBR.check(specB))):
        if v["outcome"] != VBR.PROVED:
            return {"outcome": INPUT_INVALID, "profile": PROFILE,
                    "detail": "spec %s is not a valid based ring: %s" % (tag, v["detail"])}
    isos = isomorphisms(specA, specB)
    if isos:
        return {"outcome": SAME, "profile": PROFILE, "n_isomorphisms": len(isos),
                "witness": isos[0],
                "detail": "fusion-ring isomorphism exhibited and checked on every "
                          "fusion coefficient (necessary, not sufficient, for "
                          "fusion-category or braided equivalence)"}
    la, lb = _parse(specA)[0], _parse(specB)[0]
    if len(la) != len(lb):
        cert = "different rank (%d vs %d)" % (len(la), len(lb))
    else:
        cert = "distinct canonical forms (%s vs %s)" % (
            canonical_form(specA)[1], canonical_form(specB)[1])
    return {"outcome": DISTINCT, "profile": PROFILE, "certificate": cert,
            "detail": "no fusion-ring isomorphism exists (exhaustive search)"}


# ---------------------------------------------------------------------------
# R3b: modular-data equivalence -- the refinement of the fusion-ring sieve.
# ---------------------------------------------------------------------------

def _modular_data(check_result):
    """The twists (T) and unnormalised Gauss sum of a proved pseudo-unitary MTC. Comparing
    the twists under a fusion-ring isomorphism is exactly modular-data equivalence:
    the S-matrix is a fixed function S = f(N, theta, d) of the fusion ring and the
    twists (d is the Perron dimension, determined by N), so a fusion-ring iso that
    carries the twists carries S too -- necessary (T must match) and sufficient."""
    data = check_result["data"]
    theta = {a: sympy.sympify(v) for a, v in data["twists"].items()}
    return theta, sympy.sympify(data["gauss_tilde"])


def modular_equivalent(specA, specB):
    """Refine fusion-ring identity with the gauge-invariant modular data (S, T).

    Both inputs must be verified pseudo-unitary MTCs (`verify_modular` PROVED).
    A braided equivalence is in particular a fusion-ring isomorphism carrying
    the modular data, so scan the R3a isomorphisms and keep those under which
    both T and S coincide exactly.

    Grading (honest about sufficiency):
      DISTINCT           -- no relabeling matches (S, T): rigorously inequivalent
                            braided categories, because modular data is
                            gauge-invariant. If the
                            fusion rings already differ, that is the certificate.
      MODULAR_DATA_EQUIVALENT
                         -- some relabeling matches the full (S, T). This is
                            evidence, NOT a category-equivalence proof: modular
                            data have known collisions. A rigorous SAME needs an
                            explicit gauge equivalence on (F, R). The matching
                            relabeling is returned as a candidate witness.
      NOT_PSEUDOUNITARY_MTC
                         -- a spec is outside the exact modular-data profile.
    """
    ca, cb = MOD.check(specA), MOD.check(specB)
    for tag, c in (("A", ca), ("B", cb)):
        if c["outcome"] != MOD.PROVED:
            return {"outcome": NOT_PSEUDOUNITARY_MTC, "profile": PROFILE,
                    "detail": "spec %s is not a proved pseudo-unitary MTC (%s: %s); "
                              "R3b compares exact modular data only inside that profile"
                              % (tag, c["outcome"], c["detail"])}

    isos = isomorphisms(specA, specB)
    if not isos:
        return {"outcome": DISTINCT, "profile": PROFILE,
                "certificate": "fusion rings are not isomorphic (R3a)",
                "detail": "distinct already at the fusion-ring level"}

    thA, gA = _modular_data(ca)
    thB, gB = _modular_data(cb)
    obj = list(thA)
    matching = []
    undecided = []
    for sig in isos:
        statuses = [NF.zero_status(thA[a] - thB[sig[a]]) for a in obj]
        if all(status == "zero" for status in statuses):
            matching.append(sig)
        elif "nonzero" not in statuses:
            undecided.append(sig)

    if matching:
        return {"outcome": MODULAR_DATA_EQUIVALENT, "profile": PROFILE,
                "n_matches": len(matching), "witness_relabeling": matching[0],
                "sufficiency": "modular data (S, T) coincide under this relabeling; a "
                               "necessary invariant, not a complete category invariant. "
                               "A rigorous equivalence certificate is an explicit gauge "
                               "equivalence on (F, R).",
                "detail": "indistinguishable by modular data under %d relabeling(s)"
                          % len(matching)}

    if undecided:
        return {"outcome": INDETERMINATE, "profile": PROFILE,
                "n_undecided_relabelings": len(undecided),
                "detail": "fusion rings are isomorphic, but exact modular-data equality "
                          "could not be decided for %d relabeling(s); distinctness is not "
                          "established" % len(undecided)}

    # Fusion-isomorphic, but no relabeling carries the modular data: rigorously
    # distinct braided categories (same fusion ring, different (S, T)).
    return {"outcome": DISTINCT, "profile": PROFILE,
            "certificate": "fusion-isomorphic but no relabeling matches the modular data (S, T)",
            "gauss_tilde": [str(gA), str(gB)],
            "detail": "distinct braided categories: identical fusion ring, "
                      "inequivalent modular data"}


# ---------------------------------------------------------------------------
# R3c: explicit gauge-equivalence witness -- upgrades MODULAR_EQUIVALENT (R3b)
# to a rigorous SAME by exhibiting the vertex gauge that carries (F, R) to
# (F', R') under a relabeling. Trust rests on an EXACT re-check of the
# transformation (propose the gauge, verify it), not on the gauge solver.
#
# Gauge law (multiplicity-free), on the non-unit fusion vertices u^{ab}_c:
#   [F~^{abc}_d]_{ef} = (u^{ab}_e u^{ec}_d) / (u^{bc}_f u^{af}_d) [F^{abc}_d]_{ef}
#   R~^{ab}_c        = (u^{ab}_c / u^{ba}_c) R^{ab}_c
# ---------------------------------------------------------------------------

EQUIVALENT = "EQUIVALENT"
NOT_BRAIDED = "NOT_BRAIDED"


def _braided_data(spec):
    """(labels, unit, Nc, F, R) with sympy values, for a braided-valid spec."""
    labels, unit, Nc, F = FC.fusion_data(spec)
    Rtab = {tuple(k.split("|")): FC.exact_value(v) for k, v in spec["r_symbols"].items()}

    def R(a, b, c):
        if not Nc(a, b, c):
            return sympy.Integer(0)
        if a == unit or b == unit:
            return sympy.Integer(1)
        return Rtab.get((a, b, c), sympy.Integer(0))

    return labels, unit, Nc, F, R


def _F_gauge(ug, a, b, c, d, e, f):
    return ug(a, b, e) * ug(e, c, d) / (ug(b, c, f) * ug(a, f, d))


def _R_gauge(ug, a, b, c):
    # R~^{ab}_c = (u^{ab}_c / u^{ba}_c) R^{ab}_c  (state rescaling |ab;c> -> u|ab;c>)
    return ug(a, b, c) / ug(b, a, c)


def apply_gauge(spec, u):
    """A new spec with (F, R) gauge-transformed by u -- a dict {(a,b,c): scalar}
    on the non-unit fusion vertices (unit legs fixed to 1). Same category, a
    different presentation; used to generate equivalent presentations for tests."""
    _l, unit, _Nc, F, R = _braided_data(spec)

    def ug(a, b, c):
        if a == unit or b == unit:
            return sympy.Integer(1)
        return sympy.sympify(u.get((a, b, c), 1))

    newF = {}
    for key in spec["f_symbols"]:
        a, b, c, d, e, f = key.split("|")
        newF[key] = str(sympy.simplify(_F_gauge(ug, a, b, c, d, e, f) * F(a, b, c, d, e, f)))
    newR = {}
    for key in spec["r_symbols"]:
        a, b, c = key.split("|")
        newR[key] = str(sympy.simplify(_R_gauge(ug, a, b, c) * R(a, b, c)))
    out = dict(spec)
    out["f_symbols"] = newF
    out["r_symbols"] = newR
    return out


def _verify_gauge(specA, specB, sigma, u):
    """Exact: does gauge u on A, relabeled by sigma, reproduce B on every symbol?"""
    _la, ua, _NA, FA, RA = _braided_data(specA)
    _lb, _ub, _NB, FB, RB = _braided_data(specB)

    def ug(a, b, c):
        if a == ua or b == ua:
            return sympy.Integer(1)
        return sympy.sympify(u.get((a, b, c), 1))

    # supports must correspond under sigma (no unmatched entries on either side)
    if {"|".join(sigma[x] for x in k.split("|")) for k in specA["f_symbols"]} != set(specB["f_symbols"]):
        return False
    if {"|".join(sigma[x] for x in k.split("|")) for k in specA["r_symbols"]} != set(specB["r_symbols"]):
        return False
    for key in specA["f_symbols"]:
        a, b, c, d, e, f = key.split("|")
        rhs = FB(sigma[a], sigma[b], sigma[c], sigma[d], sigma[e], sigma[f])
        if NF.zero_status(
                _F_gauge(ug, a, b, c, d, e, f) * FA(a, b, c, d, e, f) - rhs) != "zero":
            return False
    for key in specA["r_symbols"]:
        a, b, c = key.split("|")
        rhs = RB(sigma[a], sigma[b], sigma[c])
        if NF.zero_status(_R_gauge(ug, a, b, c) * RA(a, b, c) - rhs) != "zero":
            return False
    return True


def _gauge_equations(specA, specB, sigma):
    """The gauge constraints under sigma as (expo, const): prod vertex^expo = const.

    Every gauge-law exponent is +/-1 (F: u^{ab}_e u^{ec}_d / u^{bc}_f u^{af}_d;
    R: u^{ab}_c / u^{ba}_c), with unit-leg vertices dropped (u = 1). Returns None
    if the F/R support does not correspond under sigma (then no gauge can exist)."""
    _la, ua, _NcA, FA, RA = _braided_data(specA)
    _lb, _ub, _NB, FB, RB = _braided_data(specB)

    def add_vertex(expo, a, b, c, s):
        if a != ua and b != ua:                          # unit-leg gauge is fixed to 1
            expo[(a, b, c)] = expo.get((a, b, c), 0) + s

    eqs = []
    for key in specA["f_symbols"]:
        a, b, c, d, e, f = key.split("|")
        fa = FA(a, b, c, d, e, f)
        fb = FB(sigma[a], sigma[b], sigma[c], sigma[d], sigma[e], sigma[f])
        faz, fbz = NF.zero_status(fa), NF.zero_status(fb)
        if "unknown" in (faz, fbz):
            return None
        if (faz == "zero") != (fbz == "zero"):
            return None
        if faz == "zero":
            continue
        expo = {}
        add_vertex(expo, a, b, e, 1)
        add_vertex(expo, e, c, d, 1)
        add_vertex(expo, b, c, f, -1)
        add_vertex(expo, a, f, d, -1)
        eqs.append(({v: n for v, n in expo.items() if n != 0}, sympy.simplify(fb / fa)))
    for key in specA["r_symbols"]:
        a, b, c = key.split("|")
        ra, rb = RA(a, b, c), RB(sigma[a], sigma[b], sigma[c])
        raz, rbz = NF.zero_status(ra), NF.zero_status(rb)
        if "unknown" in (raz, rbz):
            return None
        if (raz == "zero") != (rbz == "zero"):
            return None
        if raz == "zero":
            continue
        expo = {}
        add_vertex(expo, a, b, c, 1)
        add_vertex(expo, b, a, c, -1)
        eqs.append(({v: n for v, n in expo.items() if n != 0}, sympy.simplify(rb / ra)))
    return eqs


def _nth_roots(rest, e0):
    """Every solution x of x**e0 = rest (e0 may be negative): the principal root times
    the |e0| roots of unity. Only candidates -- the exact _verify_gauge re-check picks
    the right branch, so all are enumerated and none trusted."""
    n = abs(e0)
    principal = sympy.simplify(rest ** sympy.Rational(1, e0))
    if n == 1:
        return [principal]
    return [sympy.simplify(principal * sympy.exp(2 * sympy.I * sympy.pi * sympy.Rational(j, n)))
            for j in range(n)]


def _eliminate(eqs, solved):
    """Complete the vertex-gauge assignment by multiplicative elimination. A single-
    unknown equation with exponent |e|=1 is a unique division; with |e|>1 (coincident
    F-law vertices, e.g. e=+/-2 giving a genuine two-valued root) it BRANCHES over all
    e-th roots and recurses -- so no valid gauge on a non-principal branch is missed.
    Returns a full {vertex: value} dict, or None if no branch closes."""
    solved = dict(solved)
    while True:
        progressed, branch = False, None
        for expo, k in eqs:
            unsolved = [v for v in expo if v not in solved]
            if not unsolved:                             # fully assigned: consistency check
                lhs = sympy.Integer(1)
                for v, n in expo.items():
                    lhs *= solved[v] ** n
                if NF.zero_status(lhs - k) != "zero":
                    return None
            elif len(unsolved) == 1:
                v0, e0 = unsolved[0], expo[unsolved[0]]
                rest = k
                for v, n in expo.items():
                    if v != v0:
                        rest = rest / solved[v] ** n
                if abs(e0) == 1:
                    solved[v0] = sympy.simplify(rest ** e0)   # unique
                    progressed = True
                elif branch is None:
                    branch = (v0, rest, e0)               # defer the multi-root step
        if progressed:
            continue                                     # applied forced divisions; re-scan
        if branch is not None:                           # only multi-root steps remain: branch
            v0, rest, e0 = branch
            for r in _nth_roots(rest, e0):
                out = _eliminate(eqs, {**solved, v0: r})
                if out is not None:
                    return out
            return None
        remaining = [v for eq in eqs for v in eq[0] if v not in solved]
        if not remaining:
            return solved
        solved[remaining[0]] = sympy.Integer(1)          # gauge freedom: fix one vertex to 1


def _solve_gauge(specA, specB, sigma):
    """Propose a gauge u by multiplicative elimination (branching over root branches
    when a variable is pinned by an exponent |e|>1), then verify it exactly. The
    verified u dict (as strings), or None.

    Trust rests on the exact re-check (_verify_gauge); the elimination is only a
    proposal, so any free-gauge choice, branch, or numeric slip is caught, never
    trusted."""
    eqs = _gauge_equations(specA, specB, sigma)
    if eqs is None:
        return None
    solved = _eliminate(eqs, {})
    if solved is None:
        return None
    u = {v: solved.get(v, sympy.Integer(1)) for eq in eqs for v in eq[0]}
    if any(NF.zero_status(val) != "nonzero" for val in u.values()):
        return None
    if _verify_gauge(specA, specB, sigma, u):
        return {"%s|%s|%s" % k: str(v) for k, v in u.items()}
    return None


def gauge_equivalent(specA, specB):
    """Rigorous braided-category equivalence via an explicit gauge witness (R3c).

    Exhibits a fusion-ring relabeling sigma and a vertex gauge u, and verifies
    EXACTLY that gauge-transforming (F, R) of A and relabeling by sigma reproduces
    (F', R') of B on every symbol -- a rigorous SAME, upgrading R3b's necessary-only
    MODULAR_EQUIVALENT. Trust rests on the exact re-check, not the gauge solver.

      EQUIVALENT     -- an explicit (sigma, u) verified.
      INDETERMINATE  -- no gauge found under any relabeling. If the modular data
                        match (R3b), this may be a genuine same-modular-data-
                        inequivalent pair (Mignard-Schauenburg) or a solver limit;
                        equivalence is not claimed either way.
      DISTINCT       -- fusion rings not isomorphic (cannot be equivalent).
      NOT_BRAIDED    -- an input is not a valid braided fusion category.
    """
    for tag, spec in (("A", specA), ("B", specB)):
        b = FC.check_braided(spec)
        if b["outcome"] != FC.PROVED:
            return {"outcome": NOT_BRAIDED, "profile": PROFILE,
                    "detail": "spec %s is not a valid braided fusion category (%s: %s)"
                              % (tag, b["outcome"], b["detail"])}
    isos = isomorphisms(specA, specB)
    if not isos:
        return {"outcome": DISTINCT, "profile": PROFILE,
                "certificate": "fusion rings are not isomorphic (R3a)", "detail": "cannot be equivalent"}
    for sigma in isos:
        u = _solve_gauge(specA, specB, sigma)
        if u is not None:
            return {"outcome": EQUIVALENT, "profile": PROFILE, "relabeling": sigma, "gauge": u,
                    "detail": "explicit gauge equivalence exhibited and checked exactly on "
                              "every F- and R-symbol (rigorous SAME)"}
    return {"outcome": INDETERMINATE, "profile": PROFILE,
            "detail": "no gauge equivalence found under any fusion-ring relabeling; if the "
                      "modular data match (R3b) this may be a genuine same-data-inequivalent "
                      "pair or a solver limitation"}


def fusion_gauge_equivalent(specA, specB):
    """Are two fusion categories on the SAME fusion ring (same labels) gauge-
    equivalent? F-only, identity relabeling -- the R4 completeness enumerator uses
    it to quotient the categorifications of a ring into distinct categories.
    Returns True iff an explicit gauge on the F-symbols is exhibited and verified."""
    a = FC.as_braided_spec(specA)
    a["r_symbols"] = {}
    b = FC.as_braided_spec(specB)
    b["r_symbols"] = {}
    sigma = {lab: lab for lab in a["basis_labels"]}
    return _solve_gauge(a, b, sigma) is not None


def fusion_category_equivalent(specA, specB):
    """Prove fusion-category equivalence by an explicit F-gauge witness.

    A failure to find a witness is not a distinctness proof: the multiplicative
    gauge proposer is not a complete orbit-decision procedure.
    """
    for tag, spec in (("A", specA), ("B", specB)):
        checked = FC.check(spec)
        if checked["outcome"] != FC.PROVED:
            return {
                "outcome": INPUT_INVALID if checked["outcome"] != FC.UNRESOLVED
                else INDETERMINATE,
                "profile": PROFILE,
                "detail": "spec %s is not a proved fusion category (%s: %s)"
                          % (tag, checked["outcome"], checked["detail"]),
            }
    isos = isomorphisms(specA, specB)
    if not isos:
        return {"outcome": DISTINCT, "profile": PROFILE,
                "certificate": "fusion rings are not isomorphic (R3a)",
                "detail": "fusion categories with non-isomorphic Grothendieck rings "
                          "cannot be equivalent"}
    a = FC.as_braided_spec(specA)
    a["r_symbols"] = {}
    b = FC.as_braided_spec(specB)
    b["r_symbols"] = {}
    for sigma in isos:
        u = _solve_gauge(a, b, sigma)
        if u is not None:
            return {
                "outcome": EQUIVALENT,
                "profile": PROFILE,
                "level": "fusion-gauge-witness",
                "relabeling": sigma,
                "gauge": u,
                "detail": "explicit F-symbol gauge equivalence exhibited and checked "
                          "exactly",
            }
    return {
        "outcome": INDETERMINATE,
        "profile": PROFILE,
        "detail": "fusion rings are isomorphic, but no complete F-gauge orbit "
                  "decision or positive gauge witness is available",
    }


# ---------------------------------------------------------------------------
# The linchpin, orchestrated: the single object-identity verdict (R3).
# ---------------------------------------------------------------------------

def equivalent(specA, specB):
    """The top-level object-identity verdict, graded and honest. Runs the ladder
    R3a (fusion ring) -> R3b (modular data) -> R3c (explicit gauge witness) and
    returns the strongest verdict reached:

      EQUIVALENT          rigorous SAME at the explicitly supplied common profile:
                          based-ring isomorphism, F-gauge witness, or F/R-gauge
                          witness (recorded in `level`).
      DISTINCT            rigorously inequivalent -- differing fusion ring or
                          modular data.
      MODULAR_DATA_EQUIVALENT
                          modular data coincide but no explicit gauge was found:
                          strong evidence, not a proof (Mignard-Schauenburg gap or
                          a solver limitation).
      INDETERMINATE       profiles differ, a verifier is unresolved, or no
                          complete gauge-orbit decision is available.
      INPUT_INVALID       an input is not a valid based ring.
    """
    fr = are_isomorphic(specA, specB)
    if fr["outcome"] in (INPUT_INVALID, DISTINCT):
        return fr

    has_f = ("f_symbols" in specA, "f_symbols" in specB)
    if not any(has_f):
        return {"outcome": EQUIVALENT, "profile": PROFILE, "level": "fusion-ring",
                "n_isomorphisms": fr["n_isomorphisms"], "witness": fr["witness"],
                "detail": "equivalent as based rings; neither input supplies "
                          "fusion-category structure"}
    if has_f[0] != has_f[1]:
        return {"outcome": INDETERMINATE, "profile": PROFILE,
                "underlying_based_ring": fr,
                "detail": "the inputs expose different profiles (one has F-symbols "
                          "and the other does not); only their based rings are proved "
                          "isomorphic"}

    fA, fB = FC.check(specA), FC.check(specB)
    if fA["outcome"] != FC.PROVED or fB["outcome"] != FC.PROVED:
        unresolved = FC.UNRESOLVED in (fA["outcome"], fB["outcome"])
        return {"outcome": INDETERMINATE if unresolved else INPUT_INVALID,
                "profile": PROFILE,
                "detail": "fusion-category profile is not proved for both inputs "
                          "(A=%s, B=%s)" % (fA["outcome"], fB["outcome"])}

    has_r = ("r_symbols" in specA, "r_symbols" in specB)
    if not any(has_r):
        return fusion_category_equivalent(specA, specB)
    if has_r[0] != has_r[1]:
        underlying = fusion_category_equivalent(specA, specB)
        return {"outcome": INDETERMINATE, "profile": PROFILE,
                "underlying_fusion_category": underlying,
                "detail": "the inputs expose different profiles (one has R-symbols "
                          "and the other does not); braided-object equivalence is "
                          "not a well-typed claim"}

    bA, bB = FC.check_braided(specA), FC.check_braided(specB)
    if not (bA["outcome"] == FC.PROVED and bB["outcome"] == FC.PROVED):
        unresolved = FC.UNRESOLVED in (bA["outcome"], bB["outcome"])
        return {"outcome": INDETERMINATE if unresolved else INPUT_INVALID,
                "profile": PROFILE,
                "detail": "braided profile is not proved for both inputs "
                          "(A=%s, B=%s)" % (bA["outcome"], bB["outcome"])}

    mA, mB = MOD.check(specA), MOD.check(specB)
    if mA["outcome"] == MOD.PROVED and mB["outcome"] == MOD.PROVED:
        me = modular_equivalent(specA, specB)
        if me["outcome"] == DISTINCT:
            return me
        ge = gauge_equivalent(specA, specB)                 # try to upgrade to a proof
        if ge["outcome"] == EQUIVALENT:
            return {"outcome": EQUIVALENT, "profile": PROFILE, "level": "gauge-witness",
                    "relabeling": ge["relabeling"], "gauge": ge["gauge"],
                    "detail": "rigorous SAME: explicit gauge equivalence on (F, R)"}
        return me                                           # modular-data match, not upgraded

    ge = gauge_equivalent(specA, specB)                     # braided, not modular
    return ge if ge["outcome"] in (EQUIVALENT, DISTINCT) else {
        "outcome": INDETERMINATE, "profile": PROFILE,
        "detail": "share a fusion ring, braided but not modular, and no gauge equivalence found"}


if __name__ == "__main__":
    import json
    import os

    here = os.path.dirname(os.path.abspath(__file__))

    def load(name):
        with open(os.path.join(here, "fixtures", name + ".json")) as fh:
            return json.load(fh)

    names = ["vec", "z3", "fibonacci", "ising", "toric_code", "vec_s3"]
    fx = {n: load(n) for n in names}

    # Hand-derived fusion-ring automorphism groups:
    #   Vec: trivial. C[Z_3]: Aut(Z_3)=Z_2 -> 2. Fibonacci, Ising: rigid -> 1.
    #   toric code = C[Z_2 x Z_2]: Aut = GL(2,2) = S_3 -> 6.
    #   Vec_S3 = C[S_3]: Aut(S_3) -> 6.
    expected = {"vec": 1, "z3": 2, "fibonacci": 1, "ising": 1,
                "toric_code": 6, "vec_s3": 6}
    print("fusion-ring automorphism groups:")
    for n in names:
        k = len(automorphisms(fx[n]))
        ok = "OK" if k == expected[n] else "MISMATCH (expected %d)" % expected[n]
        print("  %-11s |Aut| = %d   [%s]" % (n, k, ok))
        assert k == expected[n], (n, k, expected[n])

    # DISTINCT: same rank but different rings, and different ranks.
    assert are_isomorphic(fx["z3"], fx["ising"])["outcome"] == DISTINCT
    assert are_isomorphic(fx["fibonacci"], fx["ising"])["outcome"] == DISTINCT
    assert are_isomorphic(fx["toric_code"], fx["vec_s3"])["outcome"] == DISTINCT

    # SAME across a relabeling + basis reordering of the toric code.
    tc = fx["toric_code"]
    ren = {"1": "1", "e": "X", "m": "Y", "f": "Z"}
    tc2 = {
        "schema_version": tc["schema_version"],
        "convention_version": tc["convention_version"],
        "basis_labels": ["Z", "1", "X", "Y"],
        "unit_label": "1",
        "dual": {"1": "1", "X": "X", "Y": "Y", "Z": "Z"},
        "fusion_coefficients": [
            {"a": ren[e["a"]], "b": ren[e["b"]], "c": ren[e["c"]], "n": e["n"]}
            for e in tc["fusion_coefficients"]],
    }
    res = are_isomorphic(tc, tc2)
    print("toric vs relabeled+reordered toric: %s (%d isomorphisms)"
          % (res["outcome"], res.get("n_isomorphisms", 0)))
    assert res["outcome"] == SAME and res["n_isomorphisms"] == 6
    assert canonical_form(tc)[1] == canonical_form(tc2)[1], "canonical key must be relabel-invariant"
    assert canonical_form(fx["z3"])[1] != canonical_form(fx["ising"])[1], \
        "canonical key must separate non-isomorphic rings"

    print("all R3a identity self-tests passed")

    # A based-ring isomorphism is not a fusion-category-equivalence verdict.
    # The valid F-table is equivalent to itself by an explicit F-gauge witness,
    # while a same-ring but invalid F-table is rejected rather than silently
    # collapsed to the ring.
    def loadfc(name):
        with open(os.path.join(here, "fixtures", "fusion_category", name + ".json")) as fh:
            return json.load(fh)

    fcfib = loadfc("fibonacci")
    assert equivalent(fcfib, fcfib)["level"] == "fusion-gauge-witness"
    assert equivalent(fx["fibonacci"], fcfib)["outcome"] == INDETERMINATE
    assert equivalent(fcfib, loadfc("fibonacci_bad_F"))["outcome"] == INPUT_INVALID

    # ---- R3b: modular-data equivalence (on pseudo-unitary MTC fixtures) ----
    def loadb(name):
        with open(os.path.join(here, "fixtures", "braided", name + ".json")) as fh:
            return json.load(fh)

    bfib, bising, bsem, btoric = (loadb("fibonacci"), loadb("ising"),
                                  loadb("semion"), loadb("toric_code"))
    # toric code sharpens the coarse sieve: fusion-ring Aut = S_3 (6), but only the
    # twist-preserving Z_2 (f has theta=-1, so it is pinned; e,m may swap) is a
    # modular auto-equivalence -> n_matches must be 2, not 6.
    cases = [
        ("fib   vs fib",   bfib,  bfib,  MODULAR_EQUIVALENT, 1),
        ("ising vs ising", bising, bising, MODULAR_EQUIVALENT, 1),
        ("toric vs toric", btoric, btoric, MODULAR_EQUIVALENT, 2),
        ("fib   vs ising", bfib,  bising, DISTINCT, None),
        ("semion vs fib",  bsem,  bfib,  DISTINCT, None),
    ]
    print("\nmodular-data equivalence (R3b):")
    for label, A, B, exp_out, exp_n in cases:
        r = modular_equivalent(A, B)
        n = r.get("n_matches")
        note = ("%d modular match(es)" % n) if n is not None else r.get("certificate", "")
        print("  %-15s -> %-18s %s" % (label, r["outcome"], note))
        assert r["outcome"] == exp_out, (label, r)
        if exp_n is not None:
            assert n == exp_n, (label, "got", n, "expected", exp_n)

    # Pure modular discrimination: semion vs anti-semion share the fusion ring (Z_2)
    # and the (real) S-matrix, but differ in the twist (theta_s = i vs -i; c = 1 vs
    # -1). R3a cannot separate them; R3b must, via the T-matrix -> DISTINCT.
    anti_semion = dict(bsem)
    anti_semion["r_symbols"] = {"s|s|1": "-I"}
    r = modular_equivalent(bsem, anti_semion)
    print("  %-15s -> %-18s %s" % ("semion vs anti", r["outcome"], r.get("certificate", "")))
    assert r["outcome"] == DISTINCT and "modular data" in r["certificate"], r
    assert len(isomorphisms(bsem, anti_semion)) == 1, "fusion rings ARE isomorphic (both Z_2)"

    # The headline refinement, stated as an assertion: R3a(toric)=6, R3b(toric)=2.
    assert len(automorphisms(btoric)) == 6
    assert modular_equivalent(btoric, btoric)["n_matches"] == 2

    print("all R3b modular-equivalence self-tests passed")

    # ---- R3c: explicit gauge-equivalence witness ----
    print("\ngauge equivalence (R3c):")
    # a category is (trivially) equivalent to itself
    assert gauge_equivalent(bfib, bfib)["outcome"] == EQUIVALENT

    # gauge-and-recover, F law: gauge Fibonacci's F-symbols. The non-circular guard
    # is that the pentagon/hexagon checkers still accept it as a pseudo-unitary MTC with identical
    # modular data (a wrong gauge law would break the pentagon or move the data);
    # then R3c must recover an explicit gauge.
    fib_g = apply_gauge(bfib, {("tau", "tau", "tau"): sympy.Integer(3),
                               ("tau", "tau", "1"): sympy.Rational(1, 2)})
    assert MOD.check(fib_g)["outcome"] == MOD.PROVED, \
        "gauge must preserve the pseudo-unitary MTC (F law)"
    assert modular_equivalent(bfib, fib_g)["outcome"] == MODULAR_EQUIVALENT
    rg = gauge_equivalent(bfib, fib_g)
    print("  fib   vs gauged-fib   ->", rg["outcome"])
    assert rg["outcome"] == EQUIVALENT, rg

    # semion vs anti-semion differ only in the twist (an a=b vertex, where R is
    # gauge-invariant): no gauge can bridge them, so pure R3c is honestly
    # INDETERMINATE -- the DISTINCT proof is R3b's (differing modular data).
    assert gauge_equivalent(bsem, anti_semion)["outcome"] == INDETERMINATE

    print("all R3c gauge-equivalence self-tests passed")

    # ---- R3: the orchestrated linchpin verdict (R3a -> R3b -> R3c) ----
    print("\norchestrated identity verdict (R3):")
    # gauge-and-recover, R law (a != b vertices): gauge the toric code so the
    # braiding transforms non-trivially (R~^{em}_f = u^{em}_f/u^{me}_f R^{em}_f). The
    # guard (still a pseudo-unitary MTC) confirms the R law; the single equivalent() call below
    # then recovers an explicit gauge -- one 9-variable solve, not several.
    toric_g = apply_gauge(btoric, {("e", "m", "f"): sympy.Integer(2),
                                   ("m", "e", "f"): sympy.Integer(3)})
    assert MOD.check(toric_g)["outcome"] == MOD.PROVED, \
        "gauge must preserve the pseudo-unitary MTC (R law)"
    rt = equivalent(btoric, toric_g)
    print("  %-16s -> %-12s (%s)" % ("toric vs gauged", rt["outcome"], rt.get("level")))
    assert rt["outcome"] == EQUIVALENT and rt["level"] == "gauge-witness", rt

    orch = [
        ("fib   vs fib",    bfib,  bfib,        EQUIVALENT),      # gauge witness
        ("fib   vs gauged",  bfib,  fib_g,       EQUIVALENT),      # gauge witness
        ("semion vs anti",   bsem,  anti_semion, DISTINCT),        # via R3b
        ("fib   vs ising",   bfib,  bising,      DISTINCT),        # via R3a (rank)
    ]
    for label, A, B, exp in orch:
        r = equivalent(A, B)
        print("  %-16s -> %-12s (%s)" % (label, r["outcome"], r.get("level", r.get("certificate", ""))))
        assert r["outcome"] == exp, (label, r)

    print("all R3 orchestrated-verdict self-tests passed")
