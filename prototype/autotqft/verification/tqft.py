"""Physical interpretations of verified braided fusion categories.

The category evidence owner establishes complete N/F/R validity. This mathematical operation
checks additional structure in the supplied presentation and derives conditional
bosonic modular data or fermionic super-modular data. It selects no Hamiltonian,
numerical study, absolute chiral central charge or scientific admission.
"""

from __future__ import annotations

from fractions import Fraction
from functools import lru_cache
from itertools import product
import math
from pathlib import Path
import subprocess
import time

import sympy as sp
from sympy import I
from sympy.polys.polyerrors import CoercionFailed

from autotqft.backends import exact_algebraic, julia_process
from autotqft.evidence.exact_json import source_bytes, loads_source_json, reject_floats, same_source_value
from autotqft.verification.environment import scrub_source_blind
from autotqft.verification import qualification
from autotqft.verification.scalar_spec import validate_complete


PROFILE = "strict-pointed-v4-positive-ribbon@v1"
FOURTH_ROOT_PROFILE = "pointed-v4-fourth-root-positive-ribbon@v1"
SELF_DUAL_PROFILE = "self-dual-scalar-positive-cups@v1"
UNITARY_SELF_DUAL_PROFILE = "self-dual-scalar-positive-ribbon@v1"
POINTED_PROFILE = "pointed-unitary-positive-ribbon@v1"
FERMIONIC_POINTED_PROFILE = "pointed-unitary-super-modular@v1"
MATRIX_PROFILE = "matrix-supplied-unitary-ribbon@v1"
GENERAL_PROFILE = qualification.GENERAL_PROFILE
# Automatic consumers cannot supply a matrix witness merely by naming a profile.
PROFILES = (PROFILE, FOURTH_ROOT_PROFILE, SELF_DUAL_PROFILE, UNITARY_SELF_DUAL_PROFILE,
            POINTED_PROFILE, FERMIONIC_POINTED_PROFILE, GENERAL_PROFILE)
SOURCES = {
    "pointed_structure": "https://arxiv.org/abs/2005.05243v1",
    "ribbon_and_modular_data": "https://math.mit.edu/~etingof/egnobookfinal.pdf",
    "entropy": "https://arxiv.org/abs/hep-th/0510092v2",
}


def derive_general(spec, subject, witness=None, seconds=None, progress=None, *, checked=None):
    """Qualify the given braiding without a family, gauge or spin-extension choice."""
    metric = (checked or {}).get("checks", {}).get("metric")
    if metric is not None and metric["outcome"] != "PROVED":
        metric = None
    gram = None
    if witness is not None:
        if (type(witness) is not dict or set(witness) != {"complete_presentation_reference", "gram"}
                or witness["complete_presentation_reference"] != subject or type(witness["gram"]) is not dict):
            raise ValueError("The Gram witness must name this exact complete presentation.")
        gram = witness["gram"]
    report = qualification.qualify(spec, braided=True, metric_check=metric, gram=gram,
                                   seconds=seconds, progress=progress)
    return physical_predictions(spec, subject, report)


def physical_predictions(spec, subject, report):
    """Select the given braiding from its qualification and expose only its physical predictions.

    The caller binds the original presentation and its qualification. An
    independently supplied report does not establish any of these premises.
    """
    predictions = direct_observables(report)
    data = predictions["derived_data"]
    if data is not None and (data["labels"] != spec["labels"] or data["unit"] != spec["unit"]):
        raise ValueError("The native qualification returned a different basis.")
    result = {"profile": GENERAL_PROFILE, **predictions,
              "checks": report.get("checks", {}), "limitations": report.get("limitations", [])}
    if "unitarizable" in report:
        result["unitarizable"] = report["unitarizable"]
    if "supplied_gram" in report:
        result["supplied_witness"] = {"complete_presentation_reference": subject, "gram": report["supplied_gram"]}
    return result


def direct_observables(report, *, include_twist_matrix=True):
    """Select the same exact data for physical interpretation and numerical display."""
    decision = qualification.direct_interpretation(report)
    result = {"status": decision["status"], "reason": decision.get("reason"), "derived_data": None}
    if decision["status"] == "unsupported":
        return result
    if decision["status"] != "interpreted":
        # Keep proved mathematical statements usable outside the unitary physical profile.
        result["mathematical_assessment"] = {
            "scope": report.get("scope"), "status": report.get("status"),
            "unitarizable": report.get("unitarizable"), "spherical": report.get("spherical"),
            "branches": {name: {k: row[k] for k in ("subject", "status", "unitary", "reason") if k in row}
                         for name, row in report.get("interpretations", {}).items()}}
        return result
    data = dict(report["interpretations"][decision["branch"]]["data"])
    scope = {"type": decision["type"], "spacetime_dimension": "2+1",
             "subject": "given_braiding", "basis": decision["basis"],
             "S": qualification.ribbon_s_convention(decision["basis"])}
    if decision["branch"] == "bosonic_modular":
        data["vacuum_index"] = data["labels"].index(data["unit"])
        data["closed_surface_ground_space"] = qualification.closed_surface_predictions(data)
        scope["T"] = data["T_convention"]
    else:
        data["reduced"] = dict(data["reduced"])
        scope["T_squared"] = "Squared twists on fermion orbits. No spin extension selected."
        scope["modular_spin_structure"] = "Antiperiodic along both cycles of the torus."
    if include_twist_matrix:
        block, diagonal, matrix = qualification.modular_block(data, decision["basis"])
        block[matrix] = [[value if i == j else {"rat": [0, 1]} for j in range(len(block[diagonal]))]
                         for i, value in enumerate(block[diagonal])]
    reject_floats(data)
    result.update(physical_scope=scope, derived_data=data)
    return result


def _number(value):
    if value in (I, -I):
        return {"coeffs": [1, 0, 1], "root_order": "real_imag_lex_exact@v1",
                "root_index": 2 if value == I else 1}
    value = Fraction(value)
    return value.numerator if value.denominator == 1 else {
        "rational": [value.numerator, value.denominator]}


def _multiply(left, right, zero):
    return [[sum((a*b for a, b in zip(row, column)), zero)
             for column in zip(*right)] for row in left]


def _modular_data(labels, unit, duals, dimensions, total, s, twists, xi, charge, transparent, zero):
    """Assemble already checked/encoded data; this helper makes no math claim."""
    return {
        'labels': list(labels), 'unit': unit, 'vacuum_index': labels.index(unit),
        'duals': duals, 'quantum_dimensions': dimensions, 'total_quantum_dimension': total,
        'normalized_S': s, 'twists': twists,
        'topological_T': [[twists[i] if i == j else zero for j in range(len(labels))]
                          for i in range(len(labels))],
        'multiplicative_central_charge': xi, 'chiral_central_charge_mod_8': charge,
        'absolute_chiral_central_charge': None, 'transparent_simple_objects': transparent,
    }


def pointed_v4_genus_dimension(genus):
    """Closed oriented vacuum-surface prediction for this modular profile.

    This is 4**g, not a claim about a finite lattice or a surface with boundaries,
    punctures or defects. The caller must first establish profile applicability.
    """
    if type(genus) is not int or genus < 0:
        raise ValueError("Genus must be a nonnegative integer.")
    return 4**genus


def _checked_identity_metric(spec, checked):
    """Reuse F/R isometries only in this profile's exact identity metric.

    As with coherent N/F/R, the caller must bind these original predicates to
    this parent. A positive arbitrary Gram or a tag does not meet this premise.
    Alternate identity encodings may take the ordinary check path.
    """
    if checked is None or checked['checks'].get('metric', {}).get('outcome') != 'PROVED':
        return False
    identity = {'|'.join((a,b,c)): [[{'rat': [int(i == j), 1]} for j in range(n)]
                                    for i in range(n)] for a,b,c,n in spec['N'] if n}
    return same_source_value(checked['witnesses'].get('gram'), identity)


def _checked_center(checked):
    if checked is not None and checked['checks'].get('transparency', {}).get('outcome') == 'PROVED':
        return checked['checks']['transparency']['data']['transparent_simple_objects']
    return None


def _scalar_property_receiving(result, spec, checked):
    if checked is not None and result['status'] == 'interpreted':
        result['checks']['reused_property_predicates'] = (
            (['metric'] if _checked_identity_metric(spec, checked) else []) +
            (['transparency'] if _checked_center(checked) is not None else []))
    return result


def derive_pointed(spec, *, profile, progress=None, checked=None):
    """Check the selected extra structure and derive data in the supplied order.

    This mathematical consumer requires coherent complete N/F/R from category
    verification; validate_complete checks representation, not the pentagon
    or hexagons. Unit-modulus F/R provide the orthonormal pointed unitary
    structure. The canonical positive spherical structure has d(a)=1 and
    theta(a)=R(a,a), including nontrivial associators (EGNO 8.4, 8.15, 9.5).
    PROFILE selects the strict V4 domain and its original output encoding;
    POINTED_PROFILE permits general finite abelian groups and exact phases;
    FERMIONIC_POINTED_PROFILE instead requires center sVec and returns fermion
    orbits with reduced S and squared twists, not a complete spin TQFT.
    The caller selects the mathematical scope explicitly; no default scope or
    automatic classification is inferred from the category. This consumer does
    not establish retained category validity.
    Optional checked predicates must be joined to this exact parent by the
    evidence caller; only identity-metric isometries and given-braiding
    transparency are reused, not another supplied ribbon child's premises.
    The evidence/consumer boundary supplies the complete-category proof. Labels
    and source names have no semantics; fusion determines the group operation.
    """
    validate_complete(spec)
    try:
        return _scalar_property_receiving(_derive_pointed(spec, profile, progress, checked), spec, checked)
    except _UnsupportedScalar as exc:
        return {'profile': profile, 'status': 'unsupported', 'reason': str(exc), 'derived_data': None}
    except exact_algebraic.ProductExactAlgebraicOperationalUnavailable as exc:
        return {'profile': profile, 'status': 'unresolved',
                'reason': 'Exact scalar conversion did not complete: ' + str(exc), 'derived_data': None}


def _derive_pointed(spec, profile, progress, checked):
    labels = spec["labels"]
    rank = len(labels)
    fermionic = profile == FERMIONIC_POINTED_PROFILE
    general = profile in (POINTED_PROFILE, FERMIONIC_POINTED_PROFILE)

    def observe(stage, **counts):
        if progress is not None:
            try:
                progress({'stage': stage, **counts})
            except Exception:
                pass

    def unavailable(reason, *, status="unsupported", **diagnostics):
        return {"profile": profile, "status": status, "reason": reason,
                "diagnostics": diagnostics, "derived_data": None}

    if profile not in (PROFILE, FOURTH_ROOT_PROFILE, POINTED_PROFILE, FERMIONIC_POINTED_PROFILE):
        return unavailable("No implemented interpreter for the requested profile.")
    if not general and rank != 4:
        return unavailable("This interpretation requires four invertible simple objects.")
    unit = spec["unit"]
    fusion = {}
    for a, b, c, multiplicity in spec["N"]:
        if multiplicity == 0:
            continue
        if multiplicity != 1 or (a, b) in fusion:
            return unavailable("Fusion is outside the multiplicity-free pointed profile.")
        fusion[a, b] = c
    if len(fusion) != rank**2 or any(
            fusion.get((a, unit)) != a or fusion.get((unit, a)) != a or
            (not general and fusion.get((a, a)) != unit) for a in labels):
        return unavailable("Fusion is outside the requested pointed group profile.")
    if any(fusion[fusion[a, b], c] != fusion[a, fusion[b, c]] or
           fusion[a, b] != fusion[b, a] for a, b, c in product(labels, repeat=3)):
        return unavailable("The supplied fusion operation is not the required group.")
    duals = {}
    for a in labels:
        inverses = [b for b in labels if fusion[a, b] == unit]
        if len(inverses) != 1:
            return unavailable("Every simple must have a unique fusion inverse.")
        duals[a] = inverses[0]
    strict = profile == PROFILE
    f_expr, r_expr, phase_orders = _decode_coordinates(spec, observe)
    if strict and any(value != 1 for value in f_expr.values()):
        return unavailable("The current interpretation requires the supplied strict F=1 gauge.")
    if not general and not strict and any(value not in (1,I,-1,-I) for value in f_expr.values()):
        return unavailable("This profile requires exact fourth-root F phases in the supplied gauge.")
    for a, b in product(labels, repeat=2):
        raw = 1 if unit in (a, b) else r_expr[a,b,fusion[a,b]]
        if strict and raw not in (1, -1):
            return unavailable("The current interpretation requires real sign braiding.")
        if not general and raw not in (1,I,-1,-I):
            return unavailable("This profile requires exact fourth-root R phases in the supplied gauge.")
    total_expr = sp.sqrt(rank)
    dimensions = [total_expr] + ([sp.sqrt(sp.Rational(rank, 2))] if fermionic else [])
    field = _number_field(list(f_expr.values())+list(r_expr.values())+dimensions, phase_orders, observe)
    zero, one = field.zero, field.one
    total = field.from_sympy(total_expr)
    literals = set(f_expr.values()) | set(r_expr.values()) | {sp.Integer(1)}
    converted = {v: field.from_sympy(v) for v in literals}
    conjugates = {converted[v]: field.from_sympy(sp.conjugate(v)) for v in literals}
    # scientific-ref: Galindo_unitary_braiding_and_ribbon@arxiv_1209_2022v3
    if not _checked_identity_metric(spec, checked) and any(v*conjugate != one for v, conjugate in conjugates.items()):
        return unavailable("The supplied F/R coordinates are not unitary in the identity vertex metric.",
                           status="inapplicable")
    r = {(a, b): one if unit in (a, b) else converted[r_expr[a, b, fusion[a, b]]]
         for a, b in product(labels, repeat=2)}
    if strict and any(r[fusion[a, b], c] != r[a, c]*r[b, c] or
           r[a, fusion[b, c]] != r[a, b]*r[a, c]
           for a, b, c in product(labels, repeat=3)):
        return unavailable("Braiding is not a bicharacter in the supplied strict gauge.",
                           status="inapplicable")

    observe('ribbon_and_modular_data', state='started', rank=rank)
    monodromy = {(a, b): r[a, b]*r[b, a] for a, b in product(labels, repeat=2)}
    if ((not general and any(value not in (one, -one) for value in monodromy.values())) or
            any(monodromy[fusion[a, b], c] != monodromy[a, c]*monodromy[b, c] or
                monodromy[a, fusion[b, c]] != monodromy[a, b]*monodromy[a, c]
                for a, b, c in product(labels, repeat=3))):
        return unavailable("Monodromy is not the required group bicharacter.", status="inapplicable")
    twists = {a: r[a, a] for a in labels}
    # Linear categorical duality is not the Hilbert-space adjoint.
    if any(twists[duals[a]] != twists[a] for a in labels):
        return unavailable("The positive twist is not invariant under categorical duality.", status="inapplicable")
    if any(twists[fusion[a, b]] != r[a, b]*r[b, a]*twists[a]*twists[b]
           for a, b in product(labels, repeat=2)):
        return unavailable("The chosen twist does not satisfy ribbon balancing.",
                           status="inapplicable")
    transparent = _checked_center(checked)
    if transparent is None:
        transparent = [a for a in labels if all(monodromy[a, b] == one for b in labels)]
    if fermionic:
        if len(transparent) != 2 or unit not in transparent:
            return unavailable("The transparent center is not exactly sVec.",
                               status="inapplicable", transparent_simple_objects=transparent)
        f = next(a for a in transparent if a != unit)
        if fusion[f, f] != unit or twists[f] != -one:
            return unavailable("The nontrivial transparent object is not an order-two fermion with twist -1.",
                               status="inapplicable", transparent_simple_objects=transparent)
        return _pointed_fermionic_data(spec, fusion, duals, monodromy, twists, f, field, observe)
    if transparent != [unit]:
        return unavailable("Nontrivial transparent objects prevent this modular interpretation.",
                           status="inapplicable", transparent_simple_objects=transparent)
    # EGNO's positive-monodromy S pairs with inverse twists. With T=theta,
    # choose its conjugate, explicitly; self-dual V4 S is real and unchanged.
    # scientific-ref: EGNO_modular_S_twist_projective_data@tensor_categories_2015_sections_8_13_8_17
    s = [[conjugates[r[a, b]]*conjugates[r[b, a]]/total for b in labels] for a in labels]
    adjoint_s = [[monodromy[b, a]/total for b in labels] for a in labels]
    identity = [[one if a == b else zero for b in labels] for a in labels]
    charge_conjugation = [[one if a == duals[b] else zero for b in labels] for a in labels]
    xi = sum(twists.values(), zero)/total
    st = [[s[i][j]*twists[b] for j, b in enumerate(labels)] for i in range(rank)]
    if (_multiply(s, s, zero) != charge_conjugation or
            _multiply(s, adjoint_s, zero) != identity or
            _multiply(_multiply(st, st, zero), st, zero) != [[xi*x for x in row] for row in charge_conjugation]):
        return unavailable("Exact modular consistency checks failed.", status="inapplicable")
    # B(ab,x)=B(a,x)B(b,x) above plus S unitarity proves every complex
    # Verlinde coefficient: <S_ab,S_c> = delta(ab,c). This is cubic, not a
    # separate quartic summation, and omits no coefficient of the fusion tensor.
    observe('ribbon_and_modular_data', state='returned', Verlinde_coefficients=rank**3)
    encode = _field_encoder(field, observe, legacy=not general)
    xi_encoded = encode(xi)
    charge = (_central_charge(xi_encoded) if general else
              (1, I, -1, -I).index(field.to_sympy(xi))*2)

    return {
        "profile": profile, "status": "interpreted", "reason": None,
        "physical_scope": {
            "spacetime_dimension": "2+1", "type": "bosonic_unitary_modular",
            "unitary_structure": ("Identity metric on every one-dimensional fusion space; every supplied F/R coordinate has exact unit modulus." if general else
                                  "Orthonormal one-dimensional fusion spaces; F=1 and unit-modulus R." if strict else
                                  "Orthonormal one-dimensional fusion spaces; every supplied F/R coefficient is an exact unit-modulus fourth root."),
            "rigidity_and_ribbon": ("Fusion inverses give duals with associator-compatible rigidity. The canonical positive spherical structure has d(a)=1 and theta(a)=R(a,a); theta(dual(a))=theta(a), not its conjugate. Nontrivial F does not permit setting all duality maps to one." if general else
                                    "Self-duals; evaluation/coevaluation and positive pivotal dimensions equal one; theta(a)=R(a,a)." if strict else
                                    "Self-duals with associator-compatible rigidity; the canonical positive spherical structure has d(a)=1 and theta(a)=R(a,a). Nontrivial F does not permit setting all duality maps to one."),
            "framing_convention": ("S(a,b)=conjugate(R(a,b)R(b,a))/D; topological T=diag(theta), without an absolute framing phase. S^2=C and (ST)^3=xi*C; numerical cycle/action orientation must be declared independently of this target." if general else
                                   "S normalized by D; topological T is diag(theta), without an absolute framing phase."),
        },
        "derived_data": {
            **_modular_data(labels, unit, [duals[a] for a in labels], [encode(one)]*rank,
                           encode(total), [[encode(x) for x in row] for row in s],
                           [encode(twists[a]) for a in labels], xi_encoded, charge, transparent, encode(zero)),
            "fusion_table": [[fusion[a, b] for b in labels] for a in labels],
            **({"exact_encoding": "spec@v3 rationals and canonically ordered algebraic roots",
                "charge_conjugation": [[encode(v) for v in row] for row in charge_conjugation]} if general else {}),
            "R_table": [[encode(r[a, b]) for b in labels] for a in labels],
            **({"lagrangian_subgroups_in_this_profile": [[unit, a] for a in labels
                                                        if a != unit and twists[a] == one]} if not general else {}),
            "closed_surface_ground_space": {
                "genus_formula": f"{rank}**g for a nonnegative integer genus g",
                "examples": [{"genus": g, "dimension": rank**g}
                             for g in (0, 1, 2)],
                "assumptions": "Closed connected oriented vacuum surface, no punctures, boundaries or defects; a realization in the gapped topological regime.",
                "finite_lattice_exact_degeneracy": "not_implied",
            },
            "topological_entanglement_entropy": {
                "gamma_nats": {"log_base": "e", "argument": encode(total)},
                "entropy_convention": "von Neumann; S(A)=alpha*boundary_length-gamma+corrections",
                "assumptions": "Vacuum-sector ground state and contractible disk; region/complement scales large compared with the correlation length; controlled boundary corrections.",
                "discrimination": "Total quantum dimension only; equal gamma does not identify equal TQFTs.",
            },
        },
        "checks": {"fusion_products": rank**2,
                   **({"bicharacter_equations": 128} if strict else {
                       "monodromy_bicharacter_equations": 2*rank**3,
                       "unit_modulus_F_coordinates": len(spec["F"]),
                       "unit_modulus_R_coordinates": len(spec["R"]),
                       "nontrivial_associator_in_supplied_gauge": any(
                           value != 1 for value in f_expr.values()),
                       "coherence": "Required from category verification; not reverified by this consumer."}),
                   **({"ribbon_dual_equations": rank, "S_squared_is_charge_conjugation": True,
                       "Verlinde_coefficients": rank**3,
                       "Verlinde_method": "group_character_products_and_S_unitarity",
                       "coherence_reverified": False} if general else {}),
                   "balancing_equations": rank**2, "S_unitarity": True,
                   "projective_modular_relation": True, "positive_dimensions": True},
        "limitations": [
            "These are conditional theory predictions, not lattice measurements or a realization certificate.",
            "The anyon data do not fix an absolute chiral central charge or invertible sector.",
            "No lattice family, Hamiltonian, numerical geometry or expected state count is prescribed.",
            "Unavailable profile interpretation does not invalidate a verified category or rule out realization.",
        ],
        "sources": {**SOURCES, **({"unitary_ribbon": "https://arxiv.org/abs/1209.2022v3"} if general else {})},
    }


def _pointed_fermionic_data(spec, fusion, duals, monodromy, twists, fermion, field, observe):
    """Fermion-orbit data after complete pointed unitary/ribbon/center checks.

    The quotient is data, not a separately verified category or spin TQFT.
    Representatives are a readable choice in input order, with the unit first;
    all original labels and their two-element orbits remain explicit.
    """
    # scientific-ref: Bruillard_et_al_super_modular@arxiv_1603_09294v3
    labels, unit = spec['labels'], spec['unit']
    zero, one = field.zero, field.one
    partners = {a: fusion[fermion, a] for a in labels}
    if any(partners[a] == a or partners[partners[a]] != a or
           twists[partners[a]] != -twists[a] for a in labels):
        return {'profile': FERMIONIC_POINTED_PROFILE, 'status': 'unresolved', 'derived_data': None,
                'reason': 'The checked fermion did not give the required free pairing and opposite twists.'}
    pairs, representative = [], {}
    for a in [unit] + [a for a in labels if a != unit]:
        if a not in representative:
            b = partners[a]
            pairs.append([a, b])
            representative[a] = representative[b] = a
    reps = [a for a, _ in pairs]
    q = len(reps)
    reduced_total = field.from_sympy(sp.sqrt(q))
    # Positive-unitary monodromy has conjugate equal to its inverse. Its full
    # bicharacter and kernel were checked above; it descends to a nondegenerate
    # pairing on these orbits. Squared twists do not depend on the representative.
    if any(monodromy[partners[a], b] != monodromy[a, b] or
           monodromy[a, partners[b]] != monodromy[a, b] for a, b in product(labels, repeat=2)):
        return {'profile': FERMIONIC_POINTED_PROFILE, 'status': 'unresolved', 'derived_data': None,
                'reason': 'The checked monodromy did not descend to the fermion orbits.'}
    s = [[one / monodromy[a, b] / reduced_total for b in reps] for a in reps]
    adjoint = [[monodromy[b, a] / reduced_total for b in reps] for a in reps]
    identity = [[one if a == b else zero for b in reps] for a in reps]
    conjugation = [[one if a == representative[duals[b]] else zero for b in reps] for a in reps]
    if (_multiply(s, adjoint, zero) != identity or _multiply(s, s, zero) != conjugation):
        return {'profile': FERMIONIC_POINTED_PROFILE, 'status': 'unresolved', 'derived_data': None,
                'reason': 'Reduced S failed exact unitarity or charge conjugation.'}
    encode = _field_encoder(field, observe)
    observe('ribbon_and_modular_data', state='returned', fermion_orbits=q,
            reduced_Verlinde_coefficients=q**3)
    return {
        'profile': FERMIONIC_POINTED_PROFILE, 'status': 'interpreted', 'reason': None,
        'physical_scope': {
            'spacetime_dimension': '2+1', 'type': 'fermionic_super_modular',
            'unitary_structure': 'Identity fusion-space metric; all supplied scalar F/R have exact unit modulus.',
            'rigidity_and_ribbon': 'Canonical positive pointed ribbon structure, d(a)=1 and theta(a)=R(a,a); the complete transparent center is sVec.',
            'framing_convention': 'Reduced S([a],[b])=conjugate(R(a,b)R(b,a))/sqrt(full_rank/2); reduced twist_squares=theta(a)^2, with no framing phase.',
            'spin_TQFT': 'not_specified',
        },
        'derived_data': {
            'labels': list(labels), 'unit': unit, 'vacuum_index': labels.index(unit),
            'duals': [duals[a] for a in labels],
            'quantum_dimensions': [encode(one) for a in labels],
            'total_quantum_dimension': encode(field.from_sympy(sp.sqrt(len(labels)))),
            'twists': [encode(twists[a]) for a in labels],
            'transparent_simple_objects': [a for a in labels if a in (unit, fermion)],
            'local_fermion': fermion, 'fermion_pairs': pairs,
            'reduced': {
                'representatives': reps, 'vacuum_index': 0,
                'duals': [representative[duals[a]] for a in reps],
                'fusion_table': [[representative[fusion[a, b]] for b in reps] for a in reps],
                'quantum_dimensions': [encode(one) for a in reps],
                'total_quantum_dimension': encode(reduced_total),
                'normalized_S': [[encode(v) for v in row] for row in s],
                'twist_squares': [encode(twists[a]**2) for a in reps],
            },
        },
        'checks': {
            'coherence_reverified': False, 'positive_dimensions': True,
            'unit_modulus_F_coordinates': len(spec['F']), 'unit_modulus_R_coordinates': len(spec['R']),
            'monodromy_bicharacter_equations': 2*len(labels)**3,
            'balancing_equations': len(labels)**2, 'ribbon_dual_equations': len(labels),
            'center_exactly_sVec': True, 'fermion_square_is_unit': True,
            'fermion_twist_is_minus_one': True, 'free_fermion_pairing': True,
            'reduced_data_representative_independent': True,
            'reduced_S_unitarity': True, 'reduced_S_squared_is_charge_conjugation': True,
            'reduced_Verlinde_coefficients': q**3,
            'reduced_Verlinde_method': 'descended_group_character_products_and_S_unitarity',
        },
        'limitations': [
            'Requires complete category verification of the supplied N/F/R; this checks additional structure only.',
            'Fermion-orbit data are not a new complete category, a unique phase identification or a complete spin TQFT.',
            'No modular extension, spin/parity-sector state space, invertible-sector choice, central charge, charge response, ground-space count or TEE prediction is supplied.',
            'Full twists belong to the original objects; reduced twists are defined only up to sign. Equal reduced S and squared twists need not distinguish physical phases.',
            'Numerical correspondence needs independently established physical cycles, framing, spin structure and parity conventions; no lattice or measurement is prescribed.',
        ],
        'sources': {
            'unitary_ribbon': 'https://arxiv.org/abs/1209.2022v3',
            'super_modular': 'https://arxiv.org/abs/1603.09294v3',
        },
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


def _decode_coordinates(spec, observe):
    """Decode each distinct scalar once, retaining its selected embedding."""
    observe('decode_scalars', state='started', coordinates=len(spec['F'])+len(spec['R']))
    phase_orders, literals = set(), {}
    contextual = exact_algebraic.LiteralDecoder(spec.get("coefficient_field"))

    def value(raw):
        if "coordinates" in raw:
            return contextual(raw)
        token = tuple(raw['rat']) if 'rat' in raw else (tuple(raw['coeffs']), raw['root_index'])
        if token not in literals:
            if 'rat' in raw:
                literals[token] = sp.Rational(*raw['rat'])
            else:
                roots, order, _ = _interpretation_roots(tuple(raw['coeffs']))
                if order is not None:
                    phase_orders.add(order)
                literals[token] = roots[raw['root_index']-1]
        return literals[token]

    return ({tuple(key.split('|')): value(raw) for key, raw in spec['F'].items()},
            {tuple(key.split('|')): value(raw) for key, raw in spec['R'].items()}, phase_orders)


def _number_field(expressions, phase_orders, observe):
    """One exact field for coordinates, dimensions and conjugates."""
    expressions = list(dict.fromkeys(expressions))
    generators = list(dict.fromkeys(v for v in expressions + [sp.conjugate(v) for v in expressions]
                                    if v.is_Rational is not True))
    observe('exact_field', state='started', generators=len(generators))
    # Avoid a primitive-element search over every phase of one cyclotomic field.
    order = math.lcm(*phase_orders) if phase_orders else 1
    if order == 4 and all(v in (I, -I) for v in generators):
        # SymPy's rational Gaussian domain performs the same exact operations
        # without generic algebraic-number reductions for the old V4 profiles.
        observe('exact_field', state='returned', degree=2)
        return sp.QQ_I
    field = sp.QQ.algebraic_field(sp.exp(2*sp.pi*I/order)) if order > 2 else sp.QQ
    for completed, generator in enumerate(generators, 1):
        try:
            field.from_sympy(generator)
        except CoercionFailed:
            field = field.algebraic_field(generator)
        observe('exact_field', state='progress', completed=completed, total=len(generators))
    observe('exact_field', state='returned', degree=field.mod.degree() if field.is_AlgebraicField else 1)
    return field


def _field_encoder(field, observe, *, legacy=False):
    encoded = {}

    def encode(v):
        if v not in encoded:
            if legacy:
                encoded[v] = _number(field.to_sympy(v))
                return encoded[v]
            # Preserve reduced field coordinates instead of expanding a large
            # primitive element into an expensive expression-level minpoly.
            value = field.to_alg_num(v) if field.is_AlgebraicField else field.to_sympy(v)
            ordinal = len(encoded) + 1
            observe('encode_scalar', state='started', scalar=ordinal)
            try:
                encoded[v] = exact_algebraic.serialize(value)
            except Exception:
                observe('encode_scalar', state='failed', scalar=ordinal)
                raise
            observe('encode_scalar', state='returned', scalar=ordinal)
        return encoded[v]

    return encode


def _central_charge(xi_encoded):
    if xi_encoded in ({'rat': [1, 1]}, {'rat': [-1, 1]}):
        return 0 if xi_encoded['rat'][0] == 1 else 4
    _, order, exponents = _interpretation_roots(tuple(xi_encoded['coeffs']))
    if order is None:
        raise _UnsupportedScalar('No exact root-of-unity central-charge angle was established.')
    angle = Fraction(8*exponents[xi_encoded['root_index']-1], order)
    return angle.numerator if angle.denominator == 1 else {'rat': [angle.numerator, angle.denominator]}


def derive_self_dual(spec, *, profile, progress=None, checked=None):
    """Interpret coherent scalar data in an explicitly selected self-dual profile.

    SELF_DUAL_PROFILE requires positive vacuum F entries. The expanded
    UNITARY_SELF_DUAL_PROFILE permits either normalized Frobenius--Schur sign,
    retains that sign and checks its vacuum-braiding relation. Both require complete identity-
    metric F/R unitarity, positive fusion dimensions and modular consistency.
    No category name, supplied dimension vector or predicted S selects data.
    A different gauge, pivotal structure or unsupported scalar domain remains
    an unavailable interpretation, never an invalid category or no-model result.
    Category coherence is an upstream premise, not reverified here.
    Optional recorded predicates have the same caller-bound parent premise;
    an arbitrary positive Gram does not satisfy this identity-metric profile.
    """
    validate_complete(spec)
    if profile not in (SELF_DUAL_PROFILE, UNITARY_SELF_DUAL_PROFILE):
        return {"profile": profile, "status": "unsupported",
                "reason": "No implemented self-dual interpretation for the requested profile.", "derived_data": None}
    try:
        return _scalar_property_receiving(_derive_self_dual(spec, progress, profile, checked), spec, checked)
    except _UnsupportedScalar as exc:
        return {'profile': profile, 'status': 'unsupported', 'reason': str(exc), 'derived_data': None}
    except exact_algebraic.ProductExactAlgebraicOperationalUnavailable as exc:
        return {'profile': profile, 'status': 'unresolved',
                'reason': 'Exact scalar conversion did not complete: ' + str(exc), 'derived_data': None}


def _derive_self_dual(spec, progress, profile, checked):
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
    f_expr, r_expr, phase_orders = _decode_coordinates(spec, observe)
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
    literals = list(f_expr.values())+list(r_expr.values())
    field = _number_field(literals+list(d_expr.values())+[total_expr], phase_orders, observe)
    zero, one = field.zero, field.one
    F = {key:field.from_sympy(v) for key,v in f_expr.items()}
    R = {key:field.from_sympy(v) for key,v in r_expr.items()}
    d = {a:field.from_sympy(v) for a,v in d_expr.items()}
    total = field.from_sympy(total_expr)
    conjugates = {field.from_sympy(v):field.from_sympy(sp.conjugate(v)) for v in set(literals)}
    conjugates[one] = one
    def f(a,b,c,target,e,g):
        return one if unit in (a,b,c) else F[a,b,c,target,e,g]
    def r(a,b,c):
        return one if unit in (a,b) else R[a,b,c]
    blocks = nonunit = 0
    metric_checked = _checked_identity_metric(spec, checked)
    observe('unitary_F_blocks', state='started', total=rank**4)
    for completed,(a,b,c,target) in enumerate(product(labels, repeat=4),1):
        left = [e for e in labels if n.get((a,b,e),0)*n.get((e,c,target),0)]
        right = [g for g in labels if n.get((b,c,g),0)*n.get((a,g,target),0)]
        if len(left) != len(right):
            return unavailable('The complete ordered F block is not square.', labels=[a,b,c,target])
        if left:
            if not metric_checked:
                matrix = [[f(a,b,c,target,e,g) for g in right] for e in left]
                adjoint = [[conjugates[v] for v in column] for column in zip(*matrix)]
                identity = [[one if i==j else zero for j in range(len(left))] for i in range(len(left))]
                if _multiply(matrix,adjoint,zero) != identity:
                    return unavailable('The supplied ordered F block is not unitary in the identity vertex metric.', labels=[a,b,c,target])
            blocks += 1
            nonunit += int(unit not in (a,b,c))
        observe('unitary_F_blocks', state='progress', completed=completed, total=rank**4)
    if not metric_checked and any(conjugates[v]*v != one for v in R.values()):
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
    transparent = _checked_center(checked)
    if transparent is None:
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
    if (s != list(map(list,zip(*s))) or _multiply(s,s,zero) != identity or
            conjugate_s != s or
            _multiply(_multiply(st,st,zero),st,zero) != [[xi*v for v in row] for row in identity]):
        return unavailable('Exact self-dual modular consistency checks failed.')
    vacuum = labels.index(unit)
    for i,j,k in product(range(rank),repeat=3):
        recovered = sum((s[i][l]*s[j][l]*s[k][l]/s[vacuum][l] for l in range(rank)),zero)
        if recovered != n.get((labels[i],labels[j],labels[k]),0)*one:
            return unavailable('Verlinde reconstruction differs from the complete fusion tensor.')
    observe('ribbon_and_modular_data', state='returned', Verlinde_coefficients=rank**3)
    encode = _field_encoder(field, observe)
    xi_encoded = encode(xi)
    charge = _central_charge(xi_encoded)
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
        'derived_data':{**_modular_data(labels, unit, list(labels), [encode(d[a]) for a in labels],
            encode(total), [[encode(v) for v in row] for row in s], [encode(theta[a]) for a in labels],
            xi_encoded, charge, transparent, encode(zero)),
            'exact_encoding':'spec@v3 rationals and canonically ordered algebraic roots',
            **({'frobenius_schur_indicators':[indicators[a] for a in labels]} if signed else {}),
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


def derive_matrix(spec, subject, witness, seconds, progress=None, *, checked=None):
    """Check supplied extra structure for an upstream-verified exact N/F/R.

    Inputs are mathematical data and its original subject reference, not a
    lattice/category-view envelope. This checks additional structure only;
    callers still owe complete category verification for these same bytes.
    Optional checked structure is an original same-parent predicate record
    selected by the evidence caller, not a tag or independently edited view.
    Only the exact selected Gram/twists reuse its positive ribbon child.
    """
    def unavailable(status, reason, **diagnostics):
        return {'profile': MATRIX_PROFILE, 'status': status, 'reason': reason,
                'derived_data': None, 'diagnostics': diagnostics}

    if spec['indexing'] != 'multiplicity@v2':
        return unavailable('unsupported', 'This profile requires complete matrix N/F/R and its original positive proof.')
    if (not isinstance(witness, dict) or set(witness) != {
            'complete_presentation_reference', 'gram', 'twists'} or
            witness['complete_presentation_reference'] != subject):
        return unavailable('inapplicable', 'The supplied metric/twist witness must name this exact complete presentation.')
    if type(seconds) not in (int, float) or not math.isfinite(seconds) or seconds <= 0:
        raise ValueError('Matrix interpretation requires an explicit positive finite native wall budget in seconds.')
    deadline = time.monotonic() + seconds
    try:
        frozen_witness = source_bytes(witness)
    except (TypeError, ValueError):
        return unavailable('inapplicable', 'The supplied witness must be JSON data.')
    # Snapshot proposal data without imposing an identity/text protocol. The
    # native mathematical owner checks every Gram/twist coefficient exactly.
    witness = loads_source_json(frozen_witness, allow_float=True)
    child = None
    if (checked is not None and same_source_value(checked['witnesses'],
            {k: witness[k] for k in ('gram', 'twists')}) and
            checked['checks'].get('unitary_ribbon', {}).get('outcome') == 'PROVED'):
        child = {'unitary_ribbon': checked['checks']['unitary_ribbon']['data'],
                 'transparent_simple_objects': _checked_center(checked)}
    repo = Path(__file__).resolve().parents[3]

    def observe(raw):
        if progress is not None:
            try:
                event = loads_source_json(raw, allow_float=True)
                if isinstance(event, dict):
                    progress(event)
            except Exception:
                pass  # Diagnostic failures never change the scientific result.

    try:
        environment = scrub_source_blind()
        inputs = {
                'spec.json': source_bytes(spec),
                'witness.json': source_bytes({k: witness[k] for k in ('gram', 'twists')}),
                }
        if child is not None:
            inputs['checked-structure.json'] = source_bytes(child)
        with julia_process.staged_julia_inputs(inputs, prefix='autotqft-unitary-modular-') as staged:
            command = julia_process.configured_julia_command(environment,
                repo / 'prototype/jl/unitary_modular_driver.jl',
                *(Path(staged) / name for name in inputs), repo=repo, deadline=deadline)
            completed = julia_process.capture_process(command, repo=repo, environment=environment,
                deadline=deadline, observe_stderr_line=observe)
        if completed.returncode:
            return unavailable('unresolved', 'The native interpretation process did not complete.',
                               exit_code=completed.returncode,
                               stderr_tail=completed.stderr[-4096:].decode('utf-8', errors='replace'))
        native = loads_source_json(completed.stdout, allow_float=True)
        outcome = native['outcome']
        if outcome != 'PROVED':
            status = {'DEGENERATE': 'inapplicable', 'DISPROVED': 'inapplicable',
                      'INPUT_INVALID': 'inapplicable', 'INPUT_INCOMPLETE': 'inapplicable',
                      'UNSUPPORTED': 'unsupported', 'UNRESOLVED': 'unresolved'}[outcome]
            return unavailable(status, native['reason'], native_outcome=outcome,
                scope='Supplied extra structure only; the complete category proof is unchanged.',
                witness_result=native.get('data'))
        data = native['data']
        if data['labels'] != spec['labels'] or data['unit'] != spec['unit']:
            raise ValueError('native subject mismatch')
        def integer_or_exact(value):
            return value['rat'][0] if value.get('rat', [0, 0])[1] == 1 else value
        result = _modular_data(data['labels'], data['unit'], data['duals'], data['quantum_dimensions'],
            data['total_quantum_dimension'], data['normalized_S'], data['twists'],
            data['multiplicative_central_charge'], integer_or_exact(data['chiral_central_charge_mod_8']),
            data['transparent_simple_objects'], {'rat': [0, 1]})
        result.update({
            'exact_encoding': 'spec@v3 rationals and canonically ordered algebraic roots',
            'closed_surface_ground_space': {
                'genus_formula': 'sum_a (d_a/D)^(2-2g), integer g>=0',
                'examples': [{'genus': g, 'dimension': integer_or_exact(v)}
                             for g, v in enumerate(data['closed_surface_dimensions'])],
                'assumptions': 'Closed connected oriented vacuum surface without punctures, defects or boundaries; gapped topological regime.',
                'finite_lattice_exact_degeneracy': 'not_implied'},
            'topological_entanglement_entropy': {
                'gamma_nats': {'log_base': 'e', 'argument': data['total_quantum_dimension']},
                'entropy_convention': 'von Neumann disk S=alpha*boundary_length-gamma+corrections',
                'assumptions': 'Vacuum sector; region/complement scales large relative to the correlation length; controlled boundary corrections.',
                'discrimination': 'Total quantum dimension alone does not identify the TQFT.'}})
        reject_floats(result)
    except (TimeoutError, subprocess.TimeoutExpired):
        return unavailable('unresolved', 'Native interpretation exhausted its wall budget; no scientific verdict.')
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return unavailable('unresolved', 'Native interpretation unavailable or returned unusable data.',
                           failure_type=type(exc).__name__)
    return {'profile': MATRIX_PROFILE, 'status': 'interpreted', 'reason': None,
        'physical_scope': {'spacetime_dimension': '2+1', 'type': 'bosonic_unitary_modular',
            'unitary_structure': 'Supplied positive Hermitian Gram forms on all fusion spaces in the original basis; complete F/R isometries checked.',
            'rigidity_and_ribbon': 'Exact balancing, categorical duality and induced pivotal lineage; positive dimensions identify the compatible unitary ribbon child.',
            'framing_convention': 'Dual-first S(a,b)=sum_c N(dual(a),b;c) d(c) theta(c)/(theta(a)theta(b)D); T=diag(theta), S^2=C and (ST)^3=xi*C.'},
        'derived_data': result, 'checks': data['checks'], 'supplied_witness': witness,
        'limitations': [
            'Conditional TQFT predictions, not a lattice realization, measurement or admission certificate.',
            'This supplied metric and twist are checked, not inferred from a family name or synthesized.',
            'No absolute chiral central charge, invertible-sector lift, finite-size gap or numerical plan follows.',
            'Failure of this extra interpretation does not invalidate the complete category.'],
        'sources': {**SOURCES, 'unitary_ribbon': 'https://arxiv.org/abs/1209.2022v3'}}
