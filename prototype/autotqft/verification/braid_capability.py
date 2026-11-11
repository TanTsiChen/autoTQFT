"""Exact, scoped proof rules for computational capabilities of braid matrices.

Input matrices and witnesses, not descriptions or precomputed success tokens,
determine every verdict. The rules establish finite-representation statements.
Category validity, extraction from N/F/R, tensor locality across registers and
availability of supplementary gates are separate premises, never inferred.
"""
from copy import deepcopy
from dataclasses import dataclass
import json

from autotqft.backends.cyclotomic import Cyclotomic, UndecidedArithmetic
from autotqft.evidence.exact_json import loads_source_json


class InvalidCertificate(ValueError):
    pass


class UnsupportedRule(ValueError):
    pass


def require(condition, reason):
    if not condition:
        raise InvalidCertificate(reason)


@dataclass(frozen=True)
class CheckedCapability:
    """Detached output; it is a result of verification, never an input premise."""
    raw: bytes

    @property
    def document(self):
        return json.loads(self.raw)


def checked_representation(raw, *, bits=256, braid=True):
    k = Cyclotomic(raw['conductor'])
    gs = [k.matrix(g) for g in raw['generators']]
    require(bool(gs), 'missing exact generators')
    d = len(gs[0])
    require(all(len(g) == d and all(len(row) == d for row in g) for g in gs), 'inconsistent generator dimensions')
    q = k.matrix(raw['gram'])
    require(len(q) == d and len(q[0]) == d, 'wrong physical metric dimension')
    k.positive_gram(q, bits=bits)
    for g in gs:
        require(k.mm(k.mm(k.adj(g), q), g) == q, 'generator fails exact physical unitarity')
    if braid:
        for i, a in enumerate(gs):
            for j in range(i+1, len(gs)):
                b = gs[j]
                if j == i+1:
                    require(k.mm(k.mm(a, b), a) == k.mm(k.mm(b, a), b), 'adjacent braid relation fails')
                else:
                    require(k.mm(a, b) == k.mm(b, a), 'distant braid relation fails')
    return k, gs, q


def triple_from_fusion_data(data):
    """Derive both B3 generators from the selected N/F/R coordinates.

    Multiplicity indices are zero-based. The F matrix has left-tree rows and
    right-tree columns. The caller's original complete-category proof remains
    the parent premise; this function does not claim to check global coherence.
    """
    k = Cyclotomic(data['conductor'])
    labels, fusion, seen = data['labels'], {}, set()
    require(isinstance(labels, list) and len(set(labels)) == len(labels), 'distinct labels required')
    require(all(type(x) in (str, int) for x in labels), 'labels must be opaque strings or integer IDs')
    for a, b, c, count in data['N']:
        require(a in labels and b in labels and c in labels and type(count) is int and count >= 0, 'invalid fusion coefficient')
        require((a, b, c) not in seen, 'duplicate fusion coefficient')
        seen.add((a, b, c))
        if count:
            fusion[a, b, c] = count
    a, c = data['anyon'], data['total']
    require(a in labels and c in labels, 'selected charge is absent')
    def n(x, y, z):
        return fusion.get((x, y, z), 0)
    left = [[e, i, j] for e in labels for i in range(n(a, a, e)) for j in range(n(e, a, c))]
    right = [[e, i, j] for e in labels for i in range(n(a, a, e)) for j in range(n(a, e, c))]
    require(left and len(left) == len(right), 'nonempty equal-dimension fusion trees required')
    require(data['F']['left_basis'] == left and data['F']['right_basis'] == right,
            'F basis must contain every fusion and multiplicity channel in the declared order')
    f = k.matrix(data['F']['matrix'])
    require(len(f) == len(left) and len(f[0]) == len(right), 'F has wrong shape')
    r = {}
    for block in data['R']:
        e = block['outcome']
        require(e not in r and e in labels, 'duplicate or unknown R block')
        r[e] = k.matrix(block['matrix'])
        require(len(r[e]) == len(r[e][0]) == n(a, a, e), 'incomplete R multiplicity matrix')
    require(all(e in r for e, _, _ in left+right), 'required R block is absent')
    def exchange(basis):
        return [[r[e][i][j] if e == f and alpha == beta else k.zero
                 for f, j, beta in basis] for e, i, alpha in basis]
    generators = [exchange(left), k.mm(k.mm(f, exchange(right)), k.inverse(f))]
    representation = {'conductor': k.n, 'generators': [k.encode_matrix(g) for g in generators],
                      'gram': deepcopy(data['gram']), 'basis': left,
                      'subject': {'anyon': a, 'total': c}}
    checked_representation(representation)
    return representation


def _commutant_dimension(k, gs):
    d, rows = len(gs[0]), []
    for g in gs:
        for i in range(d):
            for j in range(d):
                row = [k.zero]*(d*d)
                for t in range(d):
                    row[i*d+t] += g[t][j]
                    row[t*d+j] -= g[i][t]
                rows.append(row)
    return d*d-len(k.rref(rows, d*d)[1])


def _spectrum(k, gs, exponents, order):
    d = len(gs[0])
    require(isinstance(exponents, list) and len(exponents) == d and all(type(x) is int for x in exponents), 'complete exact exchange spectrum required')
    root = k.spectral_root(order)
    exponents = [x % order for x in exponents]
    require(len(set(exponents)) == d, 'density rule requires distinct eigenvalues')
    roots, eye = [k.power(root, x) for x in exponents], k.eye(d)
    for g in gs:
        projectors = []
        for lam in roots:
            p = eye
            for other in roots:
                if other != lam:
                    p = k.mm(p, k.scale(k.sub(g, k.scale(eye, other)), k.inv(lam-other)))
            require(k.mm(p, p) == p and k.trace(p) == k.one, 'claimed exchange spectrum fails')
            require(k.mm(g, p) == k.scale(p, lam), 'spectral projector fails')
            projectors.append(p)
        require([[sum((p[i][j] for p in projectors), k.zero) for j in range(d)] for i in range(d)] == eye, 'incomplete spectral projectors')
    return exponents


def _density(raw, witness, *, bits=256):
    # scientific-ref:Larsen_Rowell_Wang_eigenvalue_density@math_0506025v3
    # Prime dimensions are tensor-indecomposable; the exact spectra below
    # satisfy the no-cycle condition and, in dimension 3, are not geometric.
    k, gs, _ = checked_representation(raw, bits=bits)
    d = len(gs[0])
    if len(gs) != 2 or d not in (2, 3):
        raise UnsupportedRule('the connected-density rule is qualified for B3 in dimensions two and three')
    require(_commutant_dimension(k, gs) == 1, 'unitary representation is reducible')
    order = witness.get('spectrum_order',k.n)
    exponents = _spectrum(k, gs, witness['spectrum_exponents'],order)
    word = witness['infinite_order_word']
    exponent = witness.get('word_power', 1)
    require(type(exponent) is int and exponent > 0, 'positive witness power required')
    tr = k.trace(k.mpow(k.word(gs, word), exponent))
    conjugated = k.automorphism(tr, witness['galois_power'])
    excess = k.mul(conjugated, k.conj(conjugated))-d*d*k.one
    require(k.positive(excess, bits=bits), 'Galois trace does not certify infinite projective order')
    # A nontrivial monomial transposition has an opposite eigenvalue pair.
    require(all((2*(x-y)) % order or (x-y) % order == 0 for i, x in enumerate(exponents) for y in exponents[i+1:]), 'monomial alternative is not excluded')
    if d == 3:
        require(not any(all((3*(y-x)) % order == 0 for y in exponents) for x in exponents), 'monomial three-cycle alternative is not excluded')
        require(all((3*x-sum(exponents)) % order for x in exponents), 'projective SO(3) alternative is not excluded')
    return {'claim': 'local_projective_density', 'status': 'proved', 'dimension': d,
            'connected_closure': f'SU({d})', 'projective_closure': f'PU({d})',
            'spectrum_exponents': exponents, 'spectrum_order':order, 'commutant_dimension': 1,
            'infinite_order_witness': {'word': word, 'power': exponent,
                                      'galois_power': witness['galois_power'], 'positive_trace_excess': k.encode(excess)},
            'proof_rule': 'compact_B3_density_dim2_dim3_v1',
            'theorem_dependency': {
                'source': 'https://arxiv.org/html/math/0506025v3',
                'locator': 'Definition (1.1), Lemma 2.1, Propositions 2.3-2.4 and Theorem 3.3',
                'role': 'compact-group spectral criterion; the dimension-two reduction and Galois infinitude witness are proved in the local design note'},
            'checked': ['positive physical metric', 'exact unitarity', 'braid relation',
                        'irreducibility', 'complete exchange spectrum', 'infinite projective image',
                        'reducible connected alternatives excluded'] + (['SO(3) excluded'] if d == 3 else []),
            'category_universality': 'unresolved',
            'remaining_for_category_universality': ['authenticated N/F/R-to-representation binding',
                'encoded entangling control', 'uniform action in every external fusion sector',
                'register composition and preparation/readout conditions']}


def _finite_image(raw, witness, *, bits=256):
    k, gs, _ = checked_representation(raw, bits=bits)
    words = witness['representative_words']
    require(isinstance(words, list) and bool(words), 'finite nonempty projective group witness required')
    elements = [k.word(gs, word) for word in words]
    keys = [k.projective_key(x) for x in elements]
    require(len(set(keys)) == len(keys), 'duplicate projective representatives')
    lookup = set(keys)
    require(k.projective_key(k.eye(len(gs[0]))) in lookup, 'identity missing from proposed group')
    generators = gs+[k.inverse(g) for g in gs]
    for element in elements:
        for g in generators:
            require(k.projective_key(k.mm(element, g)) in lookup, 'proposed finite image is not closed')
    return {'claim': 'finite_projective_braid_image', 'status': 'proved',
            'dimension': len(gs[0]), 'projective_group_order': len(elements),
            'scope': 'the supplied fixed braid representation',
            'proof_rule': 'reachable_finite_projective_closure_v1',
            'category_universality': 'unresolved',
            'nonclaims': ['no conclusion for other fusion spaces, larger strand counts, or extra operations']}


def _tensor(k, a, b):
    return [[k.mul(a[i][j], b[s][t]) for j in range(len(a[0])) for t in range(len(b[0]))]
            for i in range(len(a)) for s in range(len(b))]


def _tensor_gate_universality(raw, witness, *, bits=256):
    # scientific-ref:Brylinski_universal_gates@quant-ph_0108062v1
    # This explicitly different operation model does not relabel an additional
    # logical gate as a braid. All-pair availability is a stated circuit premise.
    require(raw['operation_model'] == 'tensor_local_gates', 'explicit tensor-local gate model required')
    local = _density(raw['local_braids'], witness['local_density'], bits=bits)
    k, local_gs, q = checked_representation(raw['local_braids'], bits=bits)
    d = len(local_gs[0])
    coupling = raw['two_site_gates']
    require(coupling['conductor'] == k.n, 'one exact coefficient field is required for this rule')
    k2, two, metric = checked_representation(coupling, bits=bits, braid=False)
    require(len(two[0]) == d*d and metric == _tensor(k, q, q), 'two-site tensor-product physical metric required')
    u = k2.word(two, witness['entangling_word'])
    product = [k.decode(x) for x in witness['product_left']], [k.decode(x) for x in witness['product_right']]
    require(all(len(v) == d and any(v) for v in product), 'nonzero product input required')
    v = [[k.mul(x, y)] for x in product[0] for y in product[1]]
    output = k.mm(u, v)
    amplitude = [[output[i*d+j][0] for j in range(d)] for i in range(d)]
    rank = len(k.rref(amplitude, d)[1])
    require(rank > 1, 'supplied gate does not entangle the witness product state')
    return {'claim': 'universal_tensor_gate_set', 'status': 'proved', 'local_dimension': d,
            'notion': 'arbitrary-accuracy circuit approximation up to global phase',
            'operation_model': 'tensor_local_gates', 'local_density': local,
            'entangled_output_schmidt_rank': rank, 'entangling_word': witness['entangling_word'],
            'proof_rule': 'dense_local_gates_plus_imprimitive_two_qudit_gate_v1',
            'theorem_dependency': {
                'source': 'https://arxiv.org/html/quant-ph/0108062v1',
                'locator': 'Theorem 1.3 and the SU(d^2) generation argument in the proof of Theorem 9.1',
                'role': 'approximate universality up to global phase in the explicitly declared tensor-local circuit model'},
            'assumptions': ['the declared local and two-site gates are available on chosen sites of arbitrary finite registers',
                            'product-state preparation and local readout'],
            'category_universality': 'unresolved',
            'nonclaims': ['availability of the additional two-site gates by braiding is not established by this circuit-model rule']}


def verify(representation, certificate, *, precision_bits=256):
    """Replay a supplied certificate. Never accept a previously printed verdict.

    False witnesses are rejected certificates, not non-universality theorems.
    Unsupported rules and undecided exact inequalities remain nonresults.
    """
    representation, certificate = deepcopy(representation), deepcopy(certificate)
    try:
        if type(precision_bits) is not int or precision_bits < 32:
            raise ValueError('precision_bits must be an integer of at least 32')
        rule = certificate['rule']
        operation = {'local_density': _density, 'finite_projective_image': _finite_image,
                     'universal_tensor_gate_set': _tensor_gate_universality}.get(rule)
        if operation is None:
            raise UnsupportedRule('no implemented mathematical checker for this rule')
        result = operation(representation, certificate['witness'], bits=precision_bits)
    except UnsupportedRule as error:
        result = {'status': 'unsupported', 'reason': str(error), 'category_universality': 'unresolved'}
    except UndecidedArithmetic as error:
        result = {'status': 'unresolved', 'reason': str(error), 'category_universality': 'unresolved'}
    except (ValueError, KeyError, TypeError, IndexError, ZeroDivisionError) as error:
        result = {'status': 'rejected_certificate', 'reason': str(error), 'category_universality': 'unresolved'}
    return CheckedCapability(json.dumps(result, ensure_ascii=True, allow_nan=False, sort_keys=True).encode())


def main(argv=None):
    import argparse
    from pathlib import Path
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path, help='JSON with representation and certificate')
    args = parser.parse_args(argv)
    data = loads_source_json(args.input.read_bytes(), label='braid capability input')
    result = verify(data['representation'], data['certificate']).document
    print(json.dumps(result, ensure_ascii=True, allow_nan=False, indent=2))
    return 0 if result['status'] == 'proved' else 2


if __name__ == '__main__':
    raise SystemExit(main())
