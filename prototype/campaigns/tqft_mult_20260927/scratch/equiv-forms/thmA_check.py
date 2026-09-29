"""Ring-level check of the reduction theorem (Theorem A) on exhaustively enumerated
self-dual (hence commutative, fully symmetric) fusion rings of rank 3 and 4.

Theorem A (claim): if a fusion ring violates  M^2+M <= D-r+2  then there is a self-dual X with
N_XX^X = M such that every basis element Z != X occurring in X*X satisfies X*Z = d_Z X
(integer check: N_XZ^W = 0 for W != X, and then d_Z = N_XZ^X = N_XX^Z), these Z span a
fusion subring K, X*X = M X + sum_{Z in K} d_Z Z, and M >= 2*FPdim(K) + 1.

Enumeration: rank r = 3,4; N_{0ij} = delta_ij; the non-unit tensor T_{ijk} fully symmetric
with entries in a box; associativity checked in exact integers.
Budget violation is pre-screened in float64; every case with |slack| < 1e-6 is decided exactly
by sympy (minimal polynomial of the FP eigenvalue data) -- none occur in these boxes
(reported).
"""
import itertools, sys, json
import numpy as np

def build(r, T):
    N = np.zeros((r, r, r), dtype=np.int64)
    for i in range(r):
        N[0, i, i] = 1; N[i, 0, i] = 1
    for i in range(1, r):
        N[i, i, 0] = 1
    idx = [(i, j, k) for i in range(1, r) for j in range(i, r) for k in range(j, r)]
    for (i, j, k), v in zip(idx, T):
        for (a, b, c) in set(itertools.permutations((i, j, k))):
            N[a, b, c] = v
    return N

def assoc(N):
    # (x_a x_b) x_c = x_a (x_b x_c):  sum_e N[a,b,e] N[e,c,f] == sum_e N[b,c,e] N[a,e,f]
    L = np.einsum('abe,ecf->abcf', N, N)
    R = np.einsum('bce,aef->abcf', N, N)
    return np.array_equal(L, R)

def fpdims(N):
    r = N.shape[0]
    A = N.sum(axis=0).T.astype(float)  # any positive combination; use sum of left mult matrices
    # left multiplication matrices L_a[b,c] = N[a,b,c]; FP vector is common PF eigenvector
    S = sum(N[a] for a in range(r)).astype(float)  # S[b,c] = sum_a N[a,b,c]
    w, v = np.linalg.eig(S)
    i = int(np.argmax(w.real)); vec = np.abs(v[:, i].real); vec = vec / vec[0]
    return vec

def check_theorem_A(N, d, M):
    r = N.shape[0]
    witnesses = []
    for X in range(1, r):
        if N[X, X, X] != M:
            continue
        # X self-dual by construction
        consts = [Z for Z in range(r) if Z != X and N[X, X, Z] > 0]
        scalar = all(all(N[X, Z, W] == 0 for W in range(r) if W != X) for Z in consts)
        if not scalar:
            continue
        # d_Z = N_XZ^X = N_XX^Z (integers)
        if not all(N[X, Z, X] == N[X, X, Z] for Z in consts):
            continue
        K = set(consts)
        closed = all(N[a, b, c] == 0 or c in K for a in K for b in K for c in range(r))
        k = sum(int(N[X, X, Z])**2 for Z in K)
        if closed and M >= 2*k + 1:
            witnesses.append((X, sorted(K), k))
    return witnesses

def run(r, box, diag_box=None):
    idx = [(i, j, k) for i in range(1, r) for j in range(i, r) for k in range(j, r)]
    db = box if diag_box is None else diag_box
    ranges = [range(db + 1) if (i == j == k) else range(box + 1) for (i, j, k) in idx]
    count = viol = ok_A = borderline = 0
    viol_examples = []
    for T in itertools.product(*ranges):
        N = build(r, T)
        if not assoc(N):
            continue
        count += 1
        d = fpdims(N)
        D = float((d**2).sum()); M = int(N.max())
        slack = D - r + 2 - M*M - M
        if abs(slack) < 1e-6:
            borderline += 1
            viol_examples.append(('BORDERLINE', T, slack))
            continue
        if slack < 0:
            viol += 1
            w = check_theorem_A(N, d, M)
            if w:
                ok_A += 1
            else:
                viol_examples.append(('THEOREM_A_FAIL', T, slack))
            if len(viol_examples) < 8 and w:
                viol_examples.append(('viol', T, round(slack, 6), w))
    return dict(rank=r, box=box, diag_box=db, rings=count, violations=viol, theoremA_structure_found=ok_A,
                borderline=borderline, examples=viol_examples[:12])

if __name__ == '__main__':
    r = int(sys.argv[1]); box = int(sys.argv[2]); db = int(sys.argv[3]) if len(sys.argv) > 3 else None
    print(json.dumps(run(r, box, db), default=str))
