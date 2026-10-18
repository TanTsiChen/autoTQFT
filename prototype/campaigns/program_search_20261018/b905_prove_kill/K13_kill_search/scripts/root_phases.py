"""Exact K11 root-phase equations for Construction A sign images.

The small universal solution family has an analytic rank certificate,
so large numbers of equivalent phase maps need not be enumerated.
"""
from pathlib import Path
import json
from algebra import affine_solve, parity, rank, echelon, reduce, span

ROOT = Path(__file__).resolve().parents[1]


def solve_root_phases(C, signs, n, fixed_dimension, enumeration_cap=17):
    one = (1 << n) - 1
    assert signs[0] == one
    b = len(signs)
    gens = signs[1:]
    equations = []
    for i, x in enumerate(gens):
        for check in C:
            # Pair with negation, whose normalized root phases vanish.
            equations.append((check << (n*i), 0))
            equations.append((((one ^ x) & check) << (n*i), parity(check & x)))
        for j in range(i):
            y = gens[j]
            for check in C:
                equations.append((((y & check) << (n*i)) ^ ((x & check) << (n*j)), 0))
    sol = affine_solve(equations, n*(b-1), certificate=True)
    out = {"variables": n*(b-1), "equations": len(equations), "consistent": sol['consistent']}
    if not sol['consistent']:
        out['contradiction'] = [[str(equations[i][0]), equations[i][1]] for i in sol['contradiction_rows']]
        out['excluded'] = True
        return out
    # All chosen signs lie in C. Hence zero is a solution, and the space
    # a_i = mu * b_i + lambda_i * 1 has dimension b.
    assert sol['particular'] == 0
    universal = [one << (i*n) for i in range(b-1)]
    universal.append(sum(x << (i*n) for i, x in enumerate(gens)))
    assert rank(universal) == b
    assert all(parity(row & u) == 0 for row, rhs in equations for u in universal)
    out.update({"solution_dimension": sol['dimension'], "universal_dimension": b,
                "phase_maps": 2**sol['dimension']})
    # General K11 compression is b <= 2 dim Z. Here all c roots have
    # nonalternating one-dimensional discriminant.
    min_z = (b+1)//2
    out['method'] = 'K11 nonalternating phase compression'
    if sol['dimension'] == b:
        # If mu=0, restrict to ker lambda; z_x=1+x. If mu=1,
        # image(a) already has dimension at least b-1 and lies in Z.
        min_z = b-1
        out['method'] = 'Complete affine root-phase family a_i = mu*b_i + lambda_i*1'
    elif sol['dimension'] <= enumeration_cap:
        best = n
        histogram = {}
        for word in span(sol['kernel']):
            a = [(word >> (i*n)) & one for i in range(b-1)]
            Z = [one] + a + [(one ^ x) & (one ^ y) for x, y in zip(gens, a)]
            Z += [(gens[i] & a[j]) ^ (gens[j] & a[i])
                  for i in range(b-1) for j in range(i)]
            z = rank(Z)
            histogram[str(z)] = histogram.get(str(z), 0) + 1
            best = min(best, z)
        min_z = best
        out['method'] = 'Exhaustive exact root-phase maps'
        out['rank_histogram'] = histogram
    out['z_lower'] = min_z
    out['r_upper'] = min(b+n//2, b+fixed_dimension-min_z)
    out['excluded'] = out['r_upper'] <= 5*n//8
    return out


def main():
    search = json.loads((ROOT/'results/code_search.json').read_text())
    lattices = json.loads((ROOT/'results/code_lattices.json').read_text())
    out = []
    for i, rec in enumerate(search['records']):
        if rec['excluded']:
            continue
        model = lattices[rec['model']]
        if model['kind'] != 'A':
            continue
        r = solve_root_phases(model['code'], rec['masks'], model['n'], rec['fixed_dimension'])
        out.append({"record": i, **r})
        if len(out) % 100 == 0:
            print('root phases', len(out), 'excluded', sum(r['excluded'] for r in out), flush=True)
    data = {"systems": len(out), "excluded": sum(r['excluded'] for r in out),
            "unresolved": sum(not r['excluded'] for r in out), "records": out}
    (ROOT/'results/root_phase_search.json').write_text(json.dumps(data, indent=2)+'\n')
    print({k:v for k,v in data.items() if k != 'records'})


if __name__ == '__main__':
    main()
