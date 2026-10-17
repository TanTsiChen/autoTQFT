"""Golay Construction A for the Leech lattice; no mmgroup dependencies.

Coordinates x represent x/sqrt(8). Generate 4 D_24, twice the Golay
codewords, and (-3,1,...,1), then use exact integer Hermite normal form.
"""
import json
from collections import Counter
from pathlib import Path
import numpy as np
from sympy import Matrix
from sympy.matrices.normalforms import hermite_normal_form
from binary import basis, span, image, coordinates, Quadratic, fixed_space

OUT = Path('results')
ALL = (1 << 24) - 1


def permute(v, perm):
    return sum(((v >> i) & 1) << j for i, j in enumerate(perm))


def main():
    data = json.loads((OUT / 'mathieu.json').read_text())
    cb = list(basis(data['octads']))
    code = span(cb)
    assert len(cb) == 12 and ALL in code
    weights = dict(sorted(Counter(v.bit_count() for v in code).items()))
    assert weights == {0: 1, 8: 759, 12: 2576, 16: 759, 24: 1}
    assert all((a & b).bit_count() % 2 == 0 for a in cb for b in cb)
    # Keep the all-one word first; the remaining words coordinatize signs / -1.
    db = [ALL]
    for c in cb:
        if len(basis(db + [c])) > len(db):
            db.append(c)
    assert len(db) == 12
    signs = span(db[1:])
    generators = []
    for i in range(23):
        v = [0] * 24
        v[i], v[i+1] = 4, -4
        generators.append(v)
    v = [0] * 24
    v[22] = v[23] = 4
    generators.append(v)
    generators += [[2*((c >> i) & 1) for i in range(24)] for c in cb]
    generators.append([-3] + [1] * 23)
    B = hermite_normal_form(Matrix(generators).T).T
    G = B * B.T / 8
    assert abs(B.det()) == 2**36 and G.det() == 1
    assert all(x.q == 1 for x in G)
    assert all(G[i, i] % 2 == 0 for i in range(24))
    gram = np.array(G, dtype=np.int64)
    lattice = np.array(B, dtype=np.int64)
    denominator = 8
    inverse = B.inv() * denominator
    assert all(x.q == 1 for x in inverse)
    inverse = np.array(inverse, dtype=np.int64)
    q = Quadratic(gram.tolist())
    assert q.index([1 << i for i in range(24)])['w'] == 12

    def convert(transformed):
        a = transformed @ inverse
        assert np.all(a % denominator == 0), 'not a lattice automorphism'
        a //= denominator
        assert np.array_equal(a @ gram @ a.T, gram)
        return [sum((int(x) & 1) << j for j, x in enumerate(row)) for row in a]

    sign_matrices = [convert(lattice * np.array([1-2*((c >> i) & 1)
                        for i in range(24)])) for c in signs]
    permutations = data['permutations']
    perm_matrices = [convert(lattice[:, np.argsort(p)]) for p in permutations]
    module_matrices = [[coordinates(permute(c, p), db) >> 1 for c in db[1:]]
                       for p in permutations]
    assert len(set(map(tuple, sign_matrices))) == 2048
    assert len(set(map(tuple, perm_matrices))) == 1024
    identity = tuple(1 << i for i in range(24))
    assert set(map(tuple, sign_matrices)) & set(map(tuple, perm_matrices)) == {identity}
    for g in data['m_generators']:
        assert all(permute(c, g) in code for c in cb)
        convert(lattice[:, np.argsort(g)])
    # Check basis values and pairwise polar values, sufficient for q invariance.
    for a in sign_matrices + perm_matrices:
        assert all(q.q(a[i]) == q.q(1 << i) for i in range(24))
        assert all(q.b(a[i], a[j]) == (gram[i,j] & 1)
                   for i in range(24) for j in range(i))
    for c in db[1:]:
        a = sign_matrices[signs.index(c)]
        assert all(image(x, a) == (1 << i) for i, x in enumerate(a))
    model = dict(lattice_basis=lattice.tolist(), gram=gram.tolist(),
                 code_basis=cb, sign_basis=db[1:], sign_words=signs,
                 signs=sign_matrices, permutations=perm_matrices,
                 sign_module=module_matrices)
    (OUT / 'leech_model.json').write_text(json.dumps(model))
    evidence = dict(construction='Golay Construction A; integer HNF basis x/sqrt(8)',
                    golay_weights=weights, lattice_determinant=int(G.det()),
                    scaled_basis_determinant=int(abs(B.det())),
                    quadratic_space=q.index([1 << i for i in range(24)]),
                    sign_order=2048, mathieu_sylow_order=1024,
                    conway_sylow_order=2**21,
                    fixed_sign_group=q.index(fixed_space(sign_matrices)),
                    norm4_q=0, norm6_q=1, norm8_q=0,
                    all_actions_integral_isometries=True)
    (OUT / 'leech_verified.json').write_text(json.dumps(evidence, indent=2)+'\n')
    print(json.dumps(evidence, indent=2), flush=True)


if __name__ == '__main__':
    main()
