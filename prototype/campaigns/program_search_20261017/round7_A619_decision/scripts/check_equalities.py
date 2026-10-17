"""Exact checks of the equality examples stated in the prompt."""
from collections import Counter
from pathlib import Path
import json
import sympy as sp


def invariants(spectrum):
    sets = [set(map(int, sp.factorint(d))) for d in spectrum]
    return dict(rho=sorted(set().union(*sets)), sigma=max(map(len, sets)),
                global_dimension=sum(d*d*m for d, m in spectrum.items()))


rows = []
for p, q in [(2, 3), (2, 5), (3, 7), (5, 11)]:
    assert sp.isprime(p) and sp.isprime(q) and (q-1) % p == 0
    spectrum = {1: p, p: (q*q-1)//p, q: p*(p-1)}
    stats = invariants(spectrum)
    assert stats['global_dimension'] == p*p*q*q
    assert len(stats['rho']) == 2 * stats['sigma'] == 2
    rows.append(dict(group=f'C{q} semidirect C{p}', spectrum=spectrum, invariants=stats))

qint = lambda n: sp.sin(n*sp.pi/6) / sp.sin(sp.pi/6)
spectrum = Counter()
for a in range(4):
    for b in range(4-a):
        dimension = sp.simplify(qint(a+1)*qint(b+1)*qint(a+b+2)/qint(2))
        assert dimension.is_Integer and dimension > 0
        spectrum[int(dimension)] += 1
assert spectrum == {1: 3, 2: 6, 3: 1}
rows.append(dict(category='SU(3)_3', spectrum=dict(spectrum), invariants=invariants(spectrum)))
path = Path(__file__).resolve().parents[1] / 'results/equality_checks.json'
path.write_text(json.dumps(rows, indent=2) + '\n')
print(json.dumps(rows, indent=2))
