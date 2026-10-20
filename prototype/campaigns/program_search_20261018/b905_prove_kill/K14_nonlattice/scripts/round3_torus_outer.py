"""The exact orthogonal group of the intrinsic sqrt(2) D4 torus."""
from itertools import product, permutations
from pathlib import Path
import json
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
roots = sorted({tuple((a if k == i else b if k == j else 0) for k in range(4))
                for i in range(4) for j in range(i) for a,b in product((-1,1),repeat=2)})
rindex = {r:i for i,r in enumerate(roots)}
I = 2*np.eye(4,dtype=np.int64)
swap = I[:,[1,0,2,3]]
cycle = I[:,[1,2,3,0]]
sign = I.copy(); sign[:,0] *= -1
hadamard = np.array([[1,1,1,1],[1,1,-1,-1],[1,-1,1,-1],[1,-1,-1,1]],dtype=np.int64)
gens = [swap,cycle,sign,hadamard]
def key(a): return tuple(map(int,a.flat))
group = [I]
index = {key(I):0}
for a in group:
    for g in gens:
        p = a@g
        assert np.all(p % 2 == 0)
        p //= 2
        if key(p) not in index:
            index[key(p)] = len(group)
            group.append(p)
assert len(group) == 1152
# Row basis of D4: e1-e2, e2-e3, e3-e4, e3+e4.
basis = np.array([[1,-1,0,0],[0,1,-1,0],[0,0,1,-1],[0,0,1,1]],dtype=np.int64)
# This doubled inverse is checked without floating point.
inv2 = np.array([[2,2,1,1],[0,2,1,1],[0,0,1,1],[0,0,-1,1]],dtype=np.int64)
assert np.array_equal(basis@inv2, I)
records = []
for a in group:
    p=[]
    for r in roots:
        v = np.array(r)@a
        assert np.all(v % 2 == 0)
        p.append(rindex[tuple(v//2)]+1)
    act = basis@a@inv2
    assert np.all(act % 4 == 0)
    act = act//4 % 2
    records.append(dict(matrix_twice=a.tolist(),root_permutation=p,
                        torus_two_torsion_matrix=act.tolist()))
gindices = [index[key(g)] for g in gens]
(ROOT/"results/round3_torus_group.json").write_text(json.dumps(dict(status="PASS",
    order=len(group),basis=basis.tolist(),generator_indices=gindices,elements=records),indent=2)+"\n")
gapgens = [records[i]["root_permutation"] for i in gindices]
(ROOT/"results/round3_torus_group.g").write_text("G := Group(List("+str(gapgens)+",PermList));\n")
print(json.dumps(dict(status="PASS",orthogonal_group_order=len(group))))
