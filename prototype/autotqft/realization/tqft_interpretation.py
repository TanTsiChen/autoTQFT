"""Deterministic physical interpretation of explicitly bounded category profiles.

The category evidence owner establishes complete N/F/R validity. This consumer
checks additional structure in the supplied presentation and
derives conditional bosonic 2+1D modular-TQFT data. It selects no Hamiltonian,
numerical study, absolute chiral central charge or scientific admission.
"""

from __future__ import annotations

from fractions import Fraction
from functools import lru_cache
from itertools import product
import math

import sympy as sp
from sympy import I, expand
from sympy.polys.polyerrors import CoercionFailed

from autotqft.backends import exact_algebraic
from autotqft.realization.category_input import export_category_input
from autotqft.verification.scalar_spec import validate_complete


PROFILE = "strict-pointed-v4-positive-ribbon@v1"
FOURTH_ROOT_PROFILE = "pointed-v4-fourth-root-positive-ribbon@v1"
SELF_DUAL_PROFILE = "self-dual-scalar-positive-cups@v1"
UNITARY_SELF_DUAL_PROFILE = "self-dual-scalar-positive-ribbon@v1"
PROFILES = (PROFILE, FOURTH_ROOT_PROFILE, SELF_DUAL_PROFILE, UNITARY_SELF_DUAL_PROFILE)
SOURCES = {
    "pointed_structure": "https://arxiv.org/abs/2005.05243v1",
    "ribbon_and_modular_data": "https://math.mit.edu/~etingof/egnobookfinal.pdf",
    "entropy": "https://arxiv.org/abs/hep-th/0510092v2",
}


class InterpretationUnavailable(ValueError):
    """A valid category is outside, or fails a premise of, this interpretation."""

    def __init__(self, interpretation):
        self.interpretation = interpretation
        super().__init__(interpretation["reason"])


def _number(value):
    if value in (I, -I):
        return {"coeffs": [1, 0, 1], "root_order": "real_imag_lex_exact@v1",
                "root_index": 2 if value == I else 1}
    value = Fraction(value)
    return value.numerator if value.denominator == 1 else {
        "rational": [value.numerator, value.denominator]}


def _multiply(left, right):
    return [[expand(sum(a*b for a, b in zip(row, column)))
             for column in zip(*right)] for row in left]


def _fourth_root(value):
    """Decode only exact canonical fourth roots; do not round other roots."""
    for root in (1, I, -1, -I):
        encoded = {"rat": [root, 1]} if root in (1, -1) else _number(root)
        if value == encoded:
            return root
    return None


def pointed_v4_genus_dimension(genus):
    """Closed oriented vacuum-surface prediction for this modular profile.

    This is 4**g, not a claim about a finite lattice or a surface with boundaries,
    punctures or defects. The caller must first establish profile applicability.
    """
    if type(genus) is not int or genus < 0:
        raise ValueError("Genus must be a nonnegative integer.")
    return 4**genus


def derive_pointed_v4(spec, *, profile=PROFILE):
    """Check the selected extra structure and derive data in the supplied order.

    This mathematical consumer requires coherent complete N/F/R from category
    verification; validate_complete checks representation, not the pentagon
    or hexagons. Unit-modulus F/R provide the orthonormal pointed unitary
    structure. The canonical positive spherical structure has d(a)=1 and
    theta(a)=R(a,a), including nontrivial associators (EGNO 8.4, 8.15, 9.5).
    This consumer does not establish retained category validity.
    Use interpret_retained_category for evidence-bound proposal inputs. Labels
    and source names have no semantics; fusion determines the group operation.
    """
    validate_complete(spec)
    labels = spec["labels"]

    def unavailable(reason, *, status="unsupported", **diagnostics):
        return {"profile": profile, "status": status, "reason": reason,
                "diagnostics": diagnostics, "derived_data": None}

    if profile not in (PROFILE, FOURTH_ROOT_PROFILE):
        return unavailable("No implemented interpreter for the requested profile.")
    if len(labels) != 4:
        return unavailable("This interpretation requires four invertible simple objects.")
    unit = spec["unit"]
    fusion = {}
    for a, b, c, multiplicity in spec["N"]:
        if multiplicity != 1 or (a, b) in fusion:
            return unavailable("Fusion is outside the multiplicity-free pointed profile.")
        fusion[a, b] = c
    if len(fusion) != 16 or any(
            fusion.get((a, unit)) != a or fusion.get((unit, a)) != a or
            fusion.get((a, a)) != unit for a in labels):
        return unavailable("Fusion is not the elementary abelian group of order four.")
    if any(fusion[fusion[a, b], c] != fusion[a, fusion[b, c]] or
           fusion[a, b] != fusion[b, a] for a, b, c in product(labels, repeat=3)):
        return unavailable("The supplied fusion operation is not the required group.")
    strict = profile == PROFILE
    if strict and any(value != {"rat": [1, 1]} for value in spec["F"].values()):
        return unavailable("The current interpretation requires the supplied strict F=1 gauge.")
    if not strict and any(_fourth_root(value) is None for value in spec["F"].values()):
        return unavailable("This profile requires exact fourth-root F phases in the supplied gauge.")
    r = {}
    for a, b in product(labels, repeat=2):
        raw = {"rat": [1, 1]} if unit in (a, b) else spec["R"][f"{a}|{b}|{fusion[a, b]}"]
        if strict and raw not in ({"rat": [1, 1]}, {"rat": [-1, 1]}):
            return unavailable("The current interpretation requires real sign braiding.")
        r[a, b] = _fourth_root(raw)
        if r[a, b] is None:
            return unavailable("This profile requires exact fourth-root R phases in the supplied gauge.")
    if strict and any(r[fusion[a, b], c] != r[a, c]*r[b, c] or
           r[a, fusion[b, c]] != r[a, b]*r[a, c]
           for a, b, c in product(labels, repeat=3)):
        return unavailable("Braiding is not a bicharacter in the supplied strict gauge.",
                           status="inapplicable")

    monodromy = {(a, b): r[a, b]*r[b, a] for a, b in product(labels, repeat=2)}
    if (any(value not in (1, -1) for value in monodromy.values()) or
            any(monodromy[fusion[a, b], c] != monodromy[a, c]*monodromy[b, c] or
                monodromy[a, fusion[b, c]] != monodromy[a, b]*monodromy[a, c]
                for a, b, c in product(labels, repeat=3))):
        return unavailable("Monodromy is not the required V4 sign bicharacter.", status="inapplicable")
    twists = {a: r[a, a] for a in labels}
    if any(twists[fusion[a, b]] != r[a, b]*r[b, a]*twists[a]*twists[b]
           for a, b in product(labels, repeat=2)):
        return unavailable("The chosen twist does not satisfy ribbon balancing.",
                           status="inapplicable")
    transparent = [a for a in labels if all(r[a, b]*r[b, a] == 1 for b in labels)]
    if transparent != [unit]:
        return unavailable("Nontrivial transparent objects prevent this modular interpretation.",
                           status="inapplicable", transparent_simple_objects=transparent)
    s = [[Fraction(int(monodromy[a, b]), 2) for b in labels] for a in labels]
    identity = [[int(i == j) for j in range(4)] for i in range(4)]
    s_squared = _multiply(s, s)
    xi = expand(Fraction(1, 2)*sum(twists.values()))
    st = [[s[i][j]*twists[b] for j, b in enumerate(labels)] for i in range(4)]
    if (s_squared != identity or xi not in (1, I, -1, -I) or
            _multiply(_multiply(st, st), st) != [[xi*x for x in row] for row in s_squared]):
        return unavailable("Exact modular consistency checks failed.", status="inapplicable")

    return {
        "profile": profile, "status": "interpreted", "reason": None,
        "physical_scope": {
            "spacetime_dimension": "2+1", "type": "bosonic_unitary_modular",
            "unitary_structure": ("Orthonormal one-dimensional fusion spaces; F=1 and unit-modulus R." if strict else
                                  "Orthonormal one-dimensional fusion spaces; every supplied F/R coefficient is an exact unit-modulus fourth root."),
            "rigidity_and_ribbon": ("Self-duals; evaluation/coevaluation and positive pivotal dimensions equal one; theta(a)=R(a,a)." if strict else
                                    "Self-duals with associator-compatible rigidity; the canonical positive spherical structure has d(a)=1 and theta(a)=R(a,a). Nontrivial F does not permit setting all duality maps to one."),
            "framing_convention": "S normalized by D; topological T is diag(theta), without an absolute framing phase.",
        },
        "derived_data": {
            "labels": list(labels), "unit": unit, "vacuum_index": labels.index(unit),
            "fusion_table": [[fusion[a, b] for b in labels] for a in labels],
            "duals": list(labels), "quantum_dimensions": [1]*4,
            "total_quantum_dimension": 2,
            "R_table": [[_number(r[a, b]) for b in labels] for a in labels],
            "normalized_S": [[_number(x) for x in row] for row in s],
            "twists": [_number(twists[a]) for a in labels],
            "topological_T": [[_number(twists[a]) if i == j else 0 for j in range(4)]
                              for i, a in enumerate(labels)],
            "multiplicative_central_charge": _number(xi),
            "chiral_central_charge_mod_8": (1, I, -1, -I).index(xi)*2,
            "absolute_chiral_central_charge": None,
            "transparent_simple_objects": transparent,
            "lagrangian_subgroups_in_this_profile": [[unit, a] for a in labels
                                                       if a != unit and twists[a] == 1],
            "closed_surface_ground_space": {
                "genus_formula": "4**g for a nonnegative integer genus g",
                "examples": [{"genus": g, "dimension": pointed_v4_genus_dimension(g)}
                             for g in (0, 1, 2)],
                "assumptions": "Closed connected oriented vacuum surface, no punctures, boundaries or defects; a realization in the gapped topological regime.",
                "finite_lattice_exact_degeneracy": "not_implied",
            },
            "topological_entanglement_entropy": {
                "gamma_nats": {"log_base": "e", "argument": 2},
                "entropy_convention": "von Neumann; S(A)=alpha*boundary_length-gamma+corrections",
                "assumptions": "Vacuum-sector ground state and contractible disk; region/complement scales large compared with the correlation length; controlled boundary corrections.",
                "discrimination": "Total quantum dimension only; equal gamma does not identify equal TQFTs.",
            },
        },
        "checks": {"fusion_products": 16,
                   **({"bicharacter_equations": 128} if strict else {
                       "monodromy_bicharacter_equations": 128,
                       "unit_modulus_F_coordinates": len(spec["F"]),
                       "unit_modulus_R_coordinates": len(spec["R"]),
                       "nontrivial_associator_in_supplied_gauge": any(
                           value != {"rat": [1, 1]} for value in spec["F"].values()),
                       "coherence": "Required from category verification; not reverified by this consumer."}),
                   "balancing_equations": 16, "S_unitarity": True,
                   "projective_modular_relation": True, "positive_dimensions": True},
        "limitations": [
            "These are conditional theory predictions, not lattice measurements or a realization certificate.",
            "The anyon data do not fix an absolute chiral central charge or invertible sector.",
            "No lattice family, Hamiltonian, numerical geometry or expected state count is prescribed.",
            "Unavailable profile interpretation does not invalidate a verified category or rule out realization.",
        ],
        "sources": dict(SOURCES),
    }


class _UnsupportedScalar(ValueError):
    """The selected interpretation has no qualified exact scalar conversion."""


@lru_cache(maxsize=128)
def _interpretation_roots(coefficients):
    """Use shared canonical algebraic roots, retaining exact phase angles."""
    x = sp.Symbol('x')
    polynomial = sp.Poly(list(reversed(coefficients)), x)
    if polynomial.is_cyclotomic:
        degree = polynomial.degree()
        # phi(n)^2/n >= 1/2 from its prime factors, so this search is complete.
        order = next(n for n in range(1, 2*degree**2+1)
                     if sp.totient(n) == degree and sp.Poly(sp.cyclotomic_poly(n, x), x) == polynomial)
        exponents = sorted((k for k in range(order) if math.gcd(k, order) == 1),
                           key=lambda k: (-min(k, order-k), 2*k < order))
        return tuple(sp.exp(2*sp.pi*I*sp.Rational(k, order)) for k in exponents), order, tuple(exponents)
    return tuple(exact_algebraic.canonical_exact_roots(polynomial)), None, None


def derive_self_dual(spec, *, profile=SELF_DUAL_PROFILE, progress=None):
    """Interpret coherent scalar data in an explicitly selected self-dual profile.

    The historical default requires positive vacuum F entries. The expanded
    profile permits either normalized Frobenius--Schur sign, retains that sign
    and checks its vacuum-braiding relation. Both require complete identity-
    metric F/R unitarity, positive fusion dimensions and modular consistency.
    No category name, supplied dimension vector or predicted S selects data.
    A different gauge, pivotal structure or unsupported scalar domain remains
    an unavailable interpretation, never an invalid category or no-model result.
    Category coherence is an upstream premise, not reverified here.
    """
    validate_complete(spec)
    if profile not in (SELF_DUAL_PROFILE, UNITARY_SELF_DUAL_PROFILE):
        return {"profile": profile, "status": "unsupported",
                "reason": "No implemented self-dual interpretation for the requested profile.", "derived_data": None}
    try:
        return _derive_self_dual(spec, progress, profile)
    except _UnsupportedScalar as exc:
        return {'profile': profile, 'status': 'unsupported', 'reason': str(exc), 'derived_data': None}
    except exact_algebraic.ProductExactAlgebraicOperationalUnavailable as exc:
        return {'profile': profile, 'status': 'unresolved',
                'reason': 'Exact scalar conversion did not complete: ' + str(exc), 'derived_data': None}


def _derive_self_dual(spec, progress, profile):
    labels, unit = spec['labels'], spec['unit']
    rank = len(labels)
    n = {(a,b,c): value for a,b,c,value in spec['N'] if value}

    def observe(stage, **counts):
        if progress is not None:
            try:
                progress({'stage': stage, **counts})
            except Exception:
                pass  # Observation failure never changes the mathematical result.

    def unavailable(reason, *, status='inapplicable', **diagnostics):
        return {'profile': profile, 'status': status, 'reason': reason,
                'diagnostics': diagnostics, 'derived_data': None}

    if any(n.get((a,b,unit), 0) != int(a == b) for a,b in product(labels, repeat=2)):
        return unavailable('This profile requires every simple to be self-dual.')
    if any(n.get((a,unit,b), 0) != int(a == b) or n.get((unit,a,b), 0) != int(a == b)
           for a,b in product(labels, repeat=2)):
        return unavailable('The supplied fusion unit does not have the required action.')
    observe('decode_scalars', state='started', coordinates=len(spec['F'])+len(spec['R']))
    phase_orders = set()

    def decode(raw):
        if 'rat' in raw:
            return sp.Rational(*raw['rat'])
        roots, order, _ = _interpretation_roots(tuple(raw['coeffs']))
        if order is not None:
            phase_orders.add(order)
        return roots[raw['root_index']-1]

    literals = {}
    for raw in list(spec['F'].values())+list(spec['R'].values()):
        token = tuple(raw['rat']) if 'rat' in raw else (tuple(raw['coeffs']), raw['root_index'])
        if token not in literals:
            literals[token] = decode(raw)
    def value(raw):
        return literals[tuple(raw['rat']) if 'rat' in raw else (tuple(raw['coeffs']), raw['root_index'])]
    f_expr = {tuple(key.split('|')): value(raw) for key,raw in spec['F'].items()}
    d_expr = {unit: sp.Integer(1)}
    indicators = {unit: 1}
    signed = profile == UNITARY_SELF_DUAL_PROFILE
    for a in labels:
        if a == unit:
            continue
        cup = f_expr[a,a,a,a,unit,unit]
        if signed:
            if cup.is_positive is True:
                indicators[a] = 1
            elif cup.is_negative is True:
                indicators[a] = -1
            else:
                return unavailable('The normalized vacuum F entry must be nonzero real in this unitary self-dual profile.',
                    status='inapplicable' if cup.is_zero is True or cup.is_real is False else 'unresolved', label=a)
        else:
            if cup.is_positive is not True:
                return unavailable('The supplied vacuum F entry does not establish the positive-cup gauge.',
                                   status='inapplicable' if cup.is_positive is False else 'unresolved', label=a)
            indicators[a] = 1
        d_expr[a] = indicators[a]/cup
    total_expr = sp.sqrt(sum(v*v for v in d_expr.values()))
    generators = list(literals.values())+list(d_expr.values())+[total_expr]
    generators += [sp.conjugate(v) for v in literals.values()]
    generators = list(dict.fromkeys(v for v in generators if v.is_Rational is not True))
    observe('exact_field', state='started', generators=len(generators))
    # All supplied cyclotomic phases lie in this one ordinary number field.
    # Extend it only when an actual scalar needs an additional real generator;
    # do not construct a large primitive-element expression from every phase.
    order = math.lcm(*phase_orders) if phase_orders else 1
    field = sp.QQ.algebraic_field(sp.exp(2*sp.pi*I/order)) if order > 2 else sp.QQ
    for completed, generator in enumerate(generators, 1):
        try:
            field.from_sympy(generator)
        except CoercionFailed:
            field = field.algebraic_field(generator)
        observe('exact_field', state='progress', completed=completed, total=len(generators))
    zero, one = field.zero, field.one
    observe('exact_field', state='returned', degree=field.mod.degree() if field.is_AlgebraicField else 1)
    F = {key:field.from_sympy(v) for key,v in f_expr.items()}
    R = {tuple(key.split('|')):field.from_sympy(value(raw)) for key,raw in spec['R'].items()}
    d = {a:field.from_sympy(v) for a,v in d_expr.items()}
    total = field.from_sympy(total_expr)
    conjugates = {field.from_sympy(v):field.from_sympy(sp.conjugate(v)) for v in literals.values()}
    conjugates[one] = one
    def f(a,b,c,target,e,g):
        return one if unit in (a,b,c) else F[a,b,c,target,e,g]
    def r(a,b,c):
        return one if unit in (a,b) else R[a,b,c]
    def multiply(left, right):
        return [[sum((a*b for a,b in zip(row,col)),zero) for col in zip(*right)] for row in left]
    blocks = nonunit = 0
    observe('unitary_F_blocks', state='started', total=rank**4)
    for completed,(a,b,c,target) in enumerate(product(labels, repeat=4),1):
        left = [e for e in labels if n.get((a,b,e),0)*n.get((e,c,target),0)]
        right = [g for g in labels if n.get((b,c,g),0)*n.get((a,g,target),0)]
        if len(left) != len(right):
            return unavailable('The complete ordered F block is not square.', labels=[a,b,c,target])
        if left:
            matrix = [[f(a,b,c,target,e,g) for g in right] for e in left]
            adjoint = [[conjugates[v] for v in column] for column in zip(*matrix)]
            identity = [[one if i==j else zero for j in range(len(left))] for i in range(len(left))]
            if multiply(matrix,adjoint) != identity:
                return unavailable('The supplied ordered F block is not unitary in the identity vertex metric.', labels=[a,b,c,target])
            blocks += 1
            nonunit += int(unit not in (a,b,c))
        observe('unitary_F_blocks', state='progress', completed=completed, total=rank**4)
    if any(conjugates[v]*v != one for v in R.values()):
        return unavailable('A supplied braiding coordinate is not unitary.')
    if any(d[a]*d[b] != sum((n.get((a,b,c),0)*d[c] for c in labels),zero)
           for a,b in product(labels, repeat=2)):
        return unavailable('The positive dimensions do not satisfy the complete fusion products.' if signed else
                           'The positive-cup dimensions do not satisfy the complete fusion products.')
    observe('ribbon_and_modular_data', state='started')
    theta = {a:sum((d[c]*r(a,a,c) for c in labels if n.get((a,a,c),0)),zero)/d[a] for a in labels}
    if signed and any(r(a,a,unit)*theta[a] != indicators[a]*one for a in labels):
        return unavailable('The vacuum braiding and positive trace twist disagree with the normalized self-dual indicator.')
    if any(theta[c] != theta[a]*theta[b]*r(a,b,c)*r(b,a,c) for a,b,c in n):
        return unavailable('The positive trace twist does not satisfy ribbon balancing.')
    transparent = [a for a in labels if all(r(a,b,c)*r(b,a,c)==one for b in labels for c in labels if n.get((a,b,c),0))]
    if transparent != [unit]:
        return unavailable('Nontrivial transparent simples prevent this modular interpretation.', transparent_simple_objects=transparent)
    s = [[sum((d[c]*r(a,b,c)*r(b,a,c) for c in labels if n.get((a,b,c),0)),zero)/total for b in labels] for a in labels]
    # Dimensions and D are positive real, and every R isometry was checked
    # above. Conjugate the monodromy in the exact field using those supplied
    # coordinates; converting a composite primitive element back through
    # symbolic conjugation can leave unevaluated exp/conjugate expressions.
    conjugate_s = [[sum((d[c]*conjugates[r(a,b,c)]*conjugates[r(b,a,c)]
                        for c in labels if n.get((a,b,c),0)),zero)/total
                    for b in labels] for a in labels]
    identity = [[one if i==j else zero for j in range(rank)] for i in range(rank)]
    xi = sum((d[a]*d[a]*theta[a] for a in labels),zero)/total
    st = [[s[i][j]*theta[b] for j,b in enumerate(labels)] for i in range(rank)]
    if (s != list(map(list,zip(*s))) or multiply(s,s) != identity or
            conjugate_s != s or
            multiply(multiply(st,st),st) != [[xi*v for v in row] for row in identity]):
        return unavailable('Exact self-dual modular consistency checks failed.')
    vacuum = labels.index(unit)
    for i,j,k in product(range(rank),repeat=3):
        recovered = sum((s[i][l]*s[j][l]*s[k][l]/s[vacuum][l] for l in range(rank)),zero)
        if recovered != n.get((labels[i],labels[j],labels[k]),0)*one:
            return unavailable('Verlinde reconstruction differs from the complete fusion tensor.')
    observe('ribbon_and_modular_data', state='returned', Verlinde_coefficients=rank**3)
    encoded = {}
    def encode(v):
        if v in encoded:
            return encoded[v]
        # Preserve reduced field coordinates for the shared exact encoder.
        # Expanding a primitive element can turn a small scalar into an
        # expensive expression-level Groebner minimal-polynomial computation.
        value = field.to_alg_num(v) if field.is_AlgebraicField else field.to_sympy(v)
        ordinal = len(encoded) + 1
        observe('encode_scalar', state='started', scalar=ordinal)
        try:
            result = exact_algebraic.serialize(value)
        except Exception:
            observe('encode_scalar', state='failed', scalar=ordinal)
            raise
        observe('encode_scalar', state='returned', scalar=ordinal)
        encoded[v] = result
        return result
    xi_encoded = encode(xi)
    if xi in (one,-one):
        charge = 0 if xi==one else 4
    else:
        _, order, exponents = _interpretation_roots(tuple(xi_encoded['coeffs']))
        if order is None:
            raise _UnsupportedScalar('No exact root-of-unity central-charge angle was established.')
        angle = Fraction(8*exponents[xi_encoded['root_index']-1],order)
        charge = angle.numerator if angle.denominator==1 else {'rat':[angle.numerator,angle.denominator]}
    genus = []
    for g in range(4):
        count = field.to_sympy(sum(((d[a]/total)**(2-2*g) for a in labels),zero))
        if count.is_Integer is not True or count < 1:
            return unavailable('The closed-surface prediction is not a positive exact integer.', genus=g)
        genus.append({'genus':g,'dimension':int(count)})
    observe('encode_predictions', state='started')
    result = {'profile':profile,'status':'interpreted','reason':None,
        'physical_scope':{'spacetime_dimension':'2+1','type':'bosonic_unitary_modular',
            'unitary_structure':'Identity inner product on every multiplicity-one fusion vertex; every complete ordered F block and R isometry checked.',
            'rigidity_and_ribbon':('Self-duals with oriented conjugate vectors sqrt(d)|1> and kappa sqrt(d)|1>; kappa=d F_aaa^a[1,1] is +/-1. Canonical positive spherical structure and positive trace twist; R_aa^1 theta_a=kappa_a.' if signed else
                'Self-duals and positive cups/caps of magnitude sqrt(d) with d F_aaa^a[1,1]=1; canonical positive spherical structure and its positive trace twist.'),
            'framing_convention':'S normalized by D; topological T=diag(theta), with no absolute framing phase.'},
        'derived_data':{'labels':list(labels),'unit':unit,'vacuum_index':vacuum,'duals':list(labels),
            'exact_encoding':'spec@v3 rationals and canonically ordered algebraic roots',
            'quantum_dimensions':[encode(d[a]) for a in labels],'total_quantum_dimension':encode(total),
            **({'frobenius_schur_indicators':[indicators[a] for a in labels]} if signed else {}),
            'normalized_S':[[encode(v) for v in row] for row in s],'twists':[encode(theta[a]) for a in labels],
            'topological_T':[[encode(theta[a] if i==j else zero) for j in range(rank)] for i,a in enumerate(labels)],
            'multiplicative_central_charge':xi_encoded,'chiral_central_charge_mod_8':charge,
            'absolute_chiral_central_charge':None,'transparent_simple_objects':transparent,
            'closed_surface_ground_space':{'genus_formula':'sum_a (d_a/D)^(2-2g), integer g>=0','examples':genus,
                'assumptions':'Gapped topological regime; closed connected oriented vacuum surface without punctures, defects or boundaries.',
                'finite_lattice_exact_degeneracy':'not_implied'},
            'topological_entanglement_entropy':{'gamma_nats':{'log_base':'e','argument':encode(total)},
                'entropy_convention':'von Neumann disk S=alpha*boundary_length-gamma+corrections',
                'assumptions':'Vacuum sector, region and complement large relative to the correlation length, controlled boundary corrections.',
                'discrimination':'Total quantum dimension alone does not identify the TQFT.'}},
        'checks':{'all_F_blocks':blocks,'nonunit_F_blocks':nonunit,'stored_F_coordinates':len(F),
            'stored_R_isometries':len(R),'positive_dimension_products':rank**2,'self_dual_triangle_components':rank,
            **({'oriented_duality_equations':2*rank,'vacuum_braid_indicator_relations':rank} if signed else {}),
            'balancing_channels':len(n),'S_unitarity':True,'projective_modular_relation':True,
            'Verlinde_coefficients':rank**3,'coherence_reverified':False},
        'limitations':['Conditional theory predictions, not a microscopic model, lattice measurement, phase or admission certificate.',
            ('This unit-normalized self-dual scalar unitary presentation and supported exact scalar conversion are sufficient domains, not requirements on valid categories or lattice research.' if signed else
             'This explicit self-dual positive-cup gauge and supported scalar conversion are sufficient domains, not requirements on valid categories or lattice research.'),
            'No absolute chiral central charge, invertible-sector lift, numerical plan or finite-size gap follows.'],
        'sources':{**SOURCES, **({'self_dual_indicators':'https://arxiv.org/abs/cond-mat/0506438v3'} if signed else {})}}
    observe('encode_predictions', state='returned')
    return result


def interpret_retained_category(retained_root, *, profile=PROFILE, progress=None):
    """Derive a separately bound target through the public retained-data reader."""
    return interpret_category_input(export_category_input(retained_root), profile=profile, progress=progress)


def interpret_category_input(category, *, profile=PROFILE, progress=None):
    """Derive conditional predictions from one publicly checked category view.

    The caller owns its evidence read. This pure consumer does not reopen files
    or grant verification authority to an independently supplied dictionary.
    """
    if profile not in PROFILES:
        result = {"profile": profile, "status": "unsupported",
                  "reason": "No implemented interpreter for the requested profile.",
                  "derived_data": None}
    elif (category["presentation_summary"]["completeness"] != "complete_N_F_R" or
          category["complete_presentation"]["indexing"] != "scalar@v1"):
        result = {"profile": profile, "status": "unsupported",
                  "reason": "The implemented physical profiles require complete scalar-indexed N/F/R; this is not a category validity or realization obstruction.",
                  "derived_data": None}
    elif profile in (SELF_DUAL_PROFILE, UNITARY_SELF_DUAL_PROFILE):
        result = derive_self_dual(category['complete_presentation'], profile=profile, progress=progress)
    else:
        result = derive_pointed_v4(category["complete_presentation"], profile=profile)
    return {
        **result,
        "retained_result_reference": category["retained_result_reference"],
        "complete_presentation_reference": category["construction_context"]["subject"],
        "category_verification": "Reopened by the public evidence owner; this consumer does not replace verification.",
    }


def check_supplied_interpretation(raw, category):
    """Bind a supplied physical interpretation without claiming its qualification.

    The interpretation owner supplies its scientific checks and scope. This
    input reader enforces exact category association and explicit nonpredictions;
    a status string or matching hash does not establish physical correctness.
    """
    from autotqft.evidence.exact_json import loads_exact_json
    document = loads_exact_json(raw.decode("utf-8"))
    # Old task views predate construction_context; their original subject
    # remains readable without rewriting the immutable task.
    subject = (category["construction_context"]["subject"] if "construction_context" in category
               else category["retained_result"]["body"]["artifacts"]["complete_presentation"])
    if (not isinstance(document, dict) or
            document.get("retained_result_reference") != category["retained_result_reference"] or
            document.get("complete_presentation_reference") != subject):
        raise ValueError("A supplied interpretation must bind the selected retained result and complete presentation.")
    if (document.get("status") not in {"interpreted", "unsupported", "inapplicable", "unresolved"}
            or not isinstance(document.get("profile"), str) or not document["profile"].strip()):
        raise ValueError("A supplied interpretation needs a named scope and an explicit status.")
    if document["status"] == "interpreted":
        if (not isinstance(document.get("derived_data"), dict) or
                not document.get("checks") or not document.get("limitations") or
                not (document.get("physical_scope") or document.get("physical_structure"))):
            raise ValueError("Supplied predictions need their checks, physical structure/scope and limitations.")
    elif document.get("derived_data") is not None:
        raise ValueError("An unavailable interpretation cannot supply positive derived predictions.")
    return document
