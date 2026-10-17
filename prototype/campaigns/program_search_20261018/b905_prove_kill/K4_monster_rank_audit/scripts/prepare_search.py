"""Enumerate all mixed elementary Conway images by linear extension data.

GAP supplies *all* S-conjugacy classes in S <= M24, without M24 fusion.
For each B, enumerate every U <= D^B and every cocycle modulo coboundaries
and Hom(B,U). The emitted records are a covering, not Co1 conjugacy classes.
The equations and quotient construction are derived here independently.
"""
import json
import time
from collections import Counter
from functools import lru_cache
from pathlib import Path
from binary import basis, kernel, image, transpose, span, reduce


@lru_cache(None)
def subspaces(n):
    if n == 0:
        return ((),)
    answer = []
    for u in subspaces(n-1):
        answer.append(u)
        pivots = {v.bit_length()-1 for v in u}
        free = [1 << i for i in range(n-1) if i not in pivots]
        answer.extend(((1 << (n-1)) ^ a,) + u for a in span(free))
    return tuple(answer)


def extension_data(actions):
    b = len(actions)
    differences = [[r ^ (1 << i) for i, r in enumerate(a)] for a in actions]
    transposed = [transpose(d, 11) for d in differences]
    equations = [r << (11*i) for i, rows in enumerate(transposed) for r in rows]
    for i in range(b):
        for j in range(i):
            equations += [(transposed[j][k] << (11*i)) ^
                          (transposed[i][k] << (11*j)) for k in range(11)]
    z = kernel(equations, 11*b)
    cob = basis(sum(differences[i][j] << (11*i) for i in range(b))
                for j in range(11))
    assert all((x & e).bit_count() % 2 == 0 for x in cob for e in equations)
    fixed = kernel([r for rows in transposed for r in rows], 11)
    return z, cob, fixed, equations


def main():
    out = Path('results')
    m = json.loads((out / 'mathieu.json').read_text())
    model = json.loads((out / 'leech_model.json').read_text())
    all_classes = m['elementary_classes']
    hist = Counter()
    count = cases = 0
    start = time.time()
    meta = []
    # Plain integers are convenient for a separately compiled C++ evaluator.
    with (out / 'model.txt').open('w') as f:
        for row in model['gram']:
            f.write(' '.join(map(str,row))+'\n')
        for a in model['signs'] + model['permutations']:
            f.write(' '.join(map(str,a))+'\n')
    with (out / 'parameters.txt').open('w') as f:
        for case_id, c in enumerate(all_classes):
            if c['order'] == 1:
                continue
            gens = c['generators']
            b = len(gens)
            assert 2**b == c['order']
            actions = [model['sign_module'][i] for i in gens]
            z, cob, fixed, equations = extension_data(actions)
            assert len(fixed) <= 7
            graphs = 0
            for u in subspaces(len(fixed)):
                actual = [image(v, fixed) for v in u]
                trivial = basis(list(cob) + [v << (11*i)
                                      for i in range(b) for v in actual])
                assert len(trivial) <= len(z)
                # Remainders span the quotient; every one stays a cocycle.
                representatives = basis(reduce(v, trivial) for v in z)
                assert len(representatives) == len(z)-len(trivial)
                for x in span(representatives):
                    signparts = [(x >> (11*i)) & 2047 for i in range(b)]
                    fields = [case_id, b, len(actual)] + actual
                    for si, pi in zip(signparts, gens):
                        fields += [si, pi]
                    f.write(' '.join(map(str,fields))+'\n')
                    hist[b+len(actual)] += 1
                    graphs += 1
                cases += 1
            count += graphs
            meta.append(dict(case_id=case_id, rank=b, generators=gens,
                             fixed_sign_dimension=len(fixed),
                             cocycle_dimension=len(z),
                             coboundary_dimension=len(cob),
                             kernels=len(subspaces(len(fixed))), parameters=graphs))
            if len(meta) % 25 == 0:
                print(f'{len(meta)}/751 B classes; {count} parameters; '
                      f'{time.time()-start:.1f}s', flush=True)
    summary = dict(scope='All mixed images: unfused Mathieu Sylow classes; repetitions allowed',
                   B_classes=len(meta), kernel_cases=cases, parameters=count,
                   rank_histogram=dict(sorted(hist.items())), B_data=meta,
                   subspace_counts=[len(subspaces(n)) for n in range(8)],
                   seconds=time.time()-start)
    (out / 'parameters.json').write_text(json.dumps(summary, indent=2)+'\n')
    print({k:v for k,v in summary.items() if k != 'B_data'}, flush=True)


if __name__ == '__main__':
    main()
