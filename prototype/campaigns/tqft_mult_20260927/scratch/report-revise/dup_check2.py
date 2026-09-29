# Independent confirmation of the D^w(A4) ring (non-)isomorphisms by a refined invariant
# (multiset over a of: d_a, and the multiset over b of (d_b, sorted row N_ab^*)).
import sys; sys.path.insert(0, '.')
from dpr_regen import double
from collections import Counter
def inv(N, d):
    r = len(N)
    return Counter((int(d[a]), tuple(sorted((int(d[b]), tuple(sorted((N[a][b][c], int(d[c])) for c in range(r)))) for b in range(r)))) for a in range(r))
R = {k: double('A4', k) for k in (0, 1, 2)}
I = {k: inv(*R[k]) for k in R}
print('inv0==inv1', I[0] == I[1], ' inv1==inv2', I[1] == I[2])
if I[0] != I[1]:
    diff = (I[0] - I[1]); print('present in w=0 not w=1:', list(diff.items())[:2])
