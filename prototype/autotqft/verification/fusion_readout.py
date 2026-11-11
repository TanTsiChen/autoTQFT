"""Exact physical fusion-readout probabilities derived from a bound N/F/R window.

The invariant metric is checked, not assumed Euclidean. Irreducibility binds
it up to scale to the admitted parent's physical metric. Category admission is
the joined caller's responsibility; the standalone operation is conditional.
"""
from autotqft.verification.braid_capability import checked_representation, require, _commutant_dimension
from autotqft.verification.fusion_braid_paths import FusionData


def check(window, certificate, request):
    cat = FusionData(window)
    a,c = certificate['anyon'],certificate['code_charge']
    basis, generators = cat.triple(a,c)
    grams = [g['matrix'] for g in certificate['triple_grams'] if g['total'] == c]
    require(len(grams) == 1, 'exactly one metric for the code sector is required')
    k, generators, q = checked_representation({'conductor':cat.k.n,
        'generators':[cat.k.encode_matrix(g) for g in generators], 'gram':grams[0]})
    require(_commutant_dimension(k,generators) == 1, 'unique physical metric up to scale is not established')
    outcomes = [e for e,_,_ in basis]
    require(len(outcomes) == len(set(outcomes)) and all(i == j == 0 for _,i,j in basis),
            'charge preparation/readout requires distinct multiplicity-one fusion paths')
    require(all(q[i][j] == k.zero for i in range(len(q)) for j in range(len(q)) if i != j),
            'distinct fusion-charge states are not orthogonal in the invariant metric')
    words = request['words']
    require(isinstance(words,list) and words, 'at least one finite braid word is required')
    rows = []
    for word in words:
        require(isinstance(word,list) and all(type(x) is int and 1 <= abs(x) <= 2 for x in word),
                'a B3 word must contain signed generators 1 or 2')
        u = k.word(generators,word)
        require(k.mm(k.mm(k.adj(u),q),u) == q, 'word does not preserve the physical metric')
        probabilities = [[k.mul(k.mul(q[j][j],k.inv(q[i][i])),k.mul(k.conj(u[j][i]),u[j][i]))
                          for j in range(len(q))] for i in range(len(q))]
        require(all(sum(row,k.zero) == k.one for row in probabilities), 'readout probabilities are not normalized')
        require(all(p == k.conj(p) for row in probabilities for p in row), 'nonreal physical probability')
        # Positivity follows exactly from positive q and squared moduli; no
        # floating tolerance or truncation is a proof premise.
        rows.append({'word':word, 'transition_probabilities':k.encode_matrix(probabilities)})
    if 'expected_transition_probabilities' in request:
        expected = request['expected_transition_probabilities']
        require(isinstance(expected,list) and len(expected) == len(rows), 'probability claim coverage differs')
        require(all(k.matrix(given) == k.matrix(row['transition_probabilities'])
                    for given,row in zip(expected,rows)), 'claimed readout probabilities disagree with N/F/R')
    return {'claim':'exact_fusion_charge_readout_in_the_admitted_encoding',
            'anyon':a, 'code_charge':c, 'outcomes':outcomes,
            'conductor':k.n, 'words':rows, 'physical_metric':k.encode_matrix(q),
            'metric_binding':'unique positive invariant metric up to scale',
            'word_convention':'matrix-product order; rightmost generator acts first',
            'protocol':'fresh charge-basis preparation, braid, final fusion-charge readout',
            'nonclaims':['readout probabilities alone prove universality','laboratory preparation or readout']}
