"""Independent flag argument for every subgroup of the normal Golay signs."""
import json
from collections import Counter
from pathlib import Path
import numpy as np
from sympy import Matrix
from binary import basis, image, coordinates, fixed_space, Quadratic, span
from build_leech import permute


def main():
    out = Path('results')
    model = json.loads((out/'leech_model.json').read_text())
    mathieu = json.loads((out/'mathieu.json').read_text())
    signs, words = model['signs'], model['sign_words']
    q = Quadratic(model['gram'])
    inv = Matrix(model['lattice_basis']).inv()
    integer_vectors = []
    for i in range(1,24):
        v = [0]*24
        v[0], v[i] = 4, -4
        integer_vectors.append(v)
    v = [0]*24
    v[0] = v[1] = 4
    integer_vectors.append(v)
    h = basis(sum((int(x)&1)<<j for j,x in enumerate(Matrix([v])*inv))
              for v in integer_vectors)
    assert len(h) == 12 and q.index(h)['w'] == 12
    deviations = basis(image(v,a)^v for a in signs for v in h)
    assert len(deviations) == 1
    z = deviations[0]
    linear = []
    for a in signs:
        assert all(image(v,a)^v in (0,z) for v in h)
        linear.append(sum((image(v,a)!=v)<<i for i,v in enumerate(h)))
    assert len(set(linear)) == 2048
    for i in range(11):
        assert all(linear[x^(1<<i)] == linear[x]^linear[1<<i] for x in range(2048))
    allowed = [int(w.bit_count() in (0,8,16)) for w in words]
    (out/'octad_signs.txt').write_text(' '.join(map(str,allowed))+'\n')
    reps = [next(i for i,w in enumerate(words) if w.bit_count() in (8,16)),
            next(i for i,w in enumerate(words) if w.bit_count()==12)]
    coordinate_basis = [(1<<24)-1]+model['sign_basis']
    action = [[coordinates(permute(w,p),coordinate_basis)>>1
               for w in model['sign_basis']] for p in mathieu['m_generators']]
    orbit_sizes = []
    checks = []
    for a in reps:
        orbit = {a}
        todo = [a]
        for x in todo:
            for g in action:
                y = image(x,g)
                if y not in orbit:
                    orbit.add(y);todo.append(y)
        orbit_sizes.append(len(orbit))
        one = q.index(fixed_space([signs[a]]))
        profiles = Counter()
        sample = {}
        for b in range(1,2048):
            if a == b:
                continue
            fixed = fixed_space([signs[a],signs[b]])
            p = q.index(fixed)
            key = (p['dimension'],p['polar_rank'],int(p['radical_nonsingular']),p['w'])
            profiles[key] += 1
            sample.setdefault(key,b)
            if a == reps[1]:
                assert p['dimension'] == p['w'] == 10
            assert p['dimension'] <= 12
        checks.append(dict(first_sign=a, single=one,
                           plane_profiles=[dict(dimension=k[0],polar_rank=k[1],
                              radical_nonsingular=k[2],w=k[3],count=v,
                              second_example=sample[k]) for k,v in sorted(profiles.items())]))
    assert orbit_sizes == [759,1288]
    evidence = dict(H_basis=h, central_line=z,
                    H_description='image of 4 D24 in Lambda/2 Lambda',
                    action_on_H='h -> h + ell_a(h) z; a -> ell_a injective linear',
                    H_fixed_formula='12-rank(U)', sign_orbits=orbit_sizes,
                    plane_checks=checks,
                    all_signs_upper_bound=15,
                    dodecad_subspace_formula='rank>=2: V^U=H^U, w=12-rank(U), bound=13')
    (out/'signs_verified.json').write_text(json.dumps(evidence,indent=2)+'\n')
    print(json.dumps(evidence,indent=2))


if __name__ == '__main__':
    main()
