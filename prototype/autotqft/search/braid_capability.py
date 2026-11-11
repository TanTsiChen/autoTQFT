"""Bounded certificate proposals; exact acceptance stays with verification.

The word list and projective-element limit are research choices, not a universal
decision algorithm. Failure of either search leaves the question unresolved.
"""
from math import gcd
from copy import deepcopy

from autotqft.backends.cyclotomic import Cyclotomic, UndecidedArithmetic
from autotqft.evidence.exact_json import loads_source_json
from autotqft.verification.braid_capability import checked_representation, verify


def invariant_gram(conductor, generators):
    """Propose an identity or unique trace-normalized invariant positive form.

    This selected linear solve does not decide general unitarizability. The
    receiving verifier still checks the returned form against its own matrices.
    """
    k = Cyclotomic(conductor)
    gs = [k.matrix(g) for g in generators]
    d, rows = len(gs[0]), []
    if not all(len(g)==d and len(g[0])==d for g in gs):
        raise ValueError('consistent square matrices required')
    eye = k.eye(d)
    if all(k.mm(k.adj(g),g)==eye for g in gs):
        return k.encode_matrix(k.scale(eye,k.one/d))
    for g in gs:
        for i in range(d):
            for j in range(d):
                rows.append([k.mul(k.conj(g[s][i]),g[t][j])-(k.one if (s,t)==(i,j) else k.zero)
                             for s in range(d) for t in range(d)])
    kernel = k.nullspace(rows,d*d)
    if len(kernel)!=1:
        raise ValueError('the selected invariant-form search needs a one-dimensional kernel')
    q = [kernel[0][i*d:(i+1)*d] for i in range(d)]
    q = k.scale(q,k.inv(k.trace(q)))
    k.positive_gram(q)
    return k.encode_matrix(q)


def explore(representation, *, max_projective_elements=256,
            witness_words=None, witness_powers=(1, 2, 3, 4), progress=None):
    if type(max_projective_elements) is not int or max_projective_elements < 1:
        raise ValueError('max_projective_elements must be a positive integer')
    representation = deepcopy(representation)
    k, gs, _ = checked_representation(representation)
    d, eye = len(gs[0]), k.eye(len(gs[0]))
    words = [[1, -2], [1, 2, -1, -2]] if witness_words is None else witness_words
    def event(stage, **data):
        if progress is not None:
            try:
                progress(dict(stage=stage, **data))
            except Exception:
                pass  # Optional observation cannot alter mathematical output.
    event('density_witness_search', dimension=d)
    if len(gs) == 2 and d in (2, 3):
        spectrum = [e for e in range(k.torsion_order)
                    if len(k.rref(k.sub(gs[0], k.scale(eye, k.power(k.torsion_root, e))), d)[1]) < d]
        if len(spectrum) == d:
            for word in words:
                value = k.word(gs, word)
                for exponent in witness_powers:
                    if type(exponent) is not int or exponent < 1:
                        raise ValueError('positive witness powers required')
                    tr = k.trace(k.mpow(value, exponent))
                    for embedding in range(1, k.n):
                        if gcd(embedding, k.n) != 1:
                            continue
                        t = k.automorphism(tr, embedding)
                        try:
                            positive = k.positive(k.mul(t, k.conj(t))-d*d*k.one, bits=128)
                        except UndecidedArithmetic:
                            continue
                        if not positive:
                            continue
                        certificate = {'rule': 'local_density', 'witness': {
                            'spectrum_exponents': spectrum, 'spectrum_order':k.torsion_order, 'infinite_order_word': word,
                            'word_power': exponent, 'galois_power': embedding}}
                        checked = verify(representation, certificate).document
                        if checked['status'] == 'proved':
                            event('certificate_verified', claim=checked['claim'])
                            return {'certificate': certificate, 'assessment': checked}
    event('finite_projective_closure_search', limit=max_projective_elements)
    elements, words = [eye], [[]]
    seen, cursor = {k.projective_key(eye)}, 0
    while cursor < len(elements):
        for index, generator in enumerate(gs, 1):
            new = k.mm(elements[cursor], generator)
            key = k.projective_key(new)
            if key in seen:
                continue
            if len(elements) == max_projective_elements:
                event('search_unresolved', retained=len(elements), limit=max_projective_elements)
                return {'certificate': None, 'assessment': {'status': 'unresolved',
                    'category_universality': 'unresolved', 'reason': 'bounded proposal search did not close',
                    'projective_elements_retained': len(elements), 'search_limit': max_projective_elements}}
            seen.add(key)
            elements.append(new)
            words.append(words[cursor]+[index])
        cursor += 1
        event('projective_closure', processed=cursor, retained=len(elements))
    certificate = {'rule': 'finite_projective_image', 'witness': {'representative_words': words}}
    checked = verify(representation, certificate).document
    event('certificate_verified', claim=checked.get('claim'), status=checked['status'])
    return {'certificate': certificate, 'assessment': checked}


def main(argv=None):
    import argparse
    import json
    from pathlib import Path
    import sys
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path, help='Exact braid representation JSON')
    parser.add_argument('--max-projective-elements', type=int, default=256)
    args = parser.parse_args(argv)
    representation = loads_source_json(args.input.read_bytes(), label='braid representation')
    proposal = explore(representation, max_projective_elements=args.max_projective_elements,
        progress=lambda event: print(json.dumps(event), file=sys.stderr, flush=True))
    print(json.dumps({'representation': representation, **proposal}, allow_nan=False, indent=2))
    return 0 if proposal['assessment']['status'] == 'proved' else 2


if __name__ == '__main__':
    raise SystemExit(main())
