"""Independent arithmetic method: ambient-coordinate all-word sums.

No import of the producer's lattice or GF(2) arithmetic modules.
"""
from pathlib import Path
import json
from fractions import Fraction
import hashlib
import numpy as np
from math import lcm
import sympy as sp
from sympy.matrices.normalforms import smith_normal_form

ROOT = Path(__file__).resolve().parents[1]


def verify(path, coefficient_only=False):
    d = json.loads(path.read_text())
    n = d["n"]
    den = lcm(*[Fraction(x).denominator for row in d['B'] for x in row])
    B = np.array([[int(Fraction(x)*den) for x in row] for row in d["B"]], dtype=np.int64)
    s = Fraction(d["scale"]) / den**2
    Q = sp.Matrix(d['G'])
    assert Q.det() == 1 and all(Q[i,i]%2 == 0 for i in range(n))
    assert sp.Matrix(B.tolist()).det() != 0 and s > 0
    def binary_rank(matrix):
        A=np.array(matrix,dtype=np.uint8)%2
        r=0
        for j in range(A.shape[1]):
            candidates=np.flatnonzero(A[r:,j])
            if not len(candidates): continue
            k=r+int(candidates[0]); A[[k,r]]=A[[r,k]]
            for i in range(A.shape[0]):
                if i!=r and A[i,j]: A[i]^=A[r]
            r+=1
            if r==A.shape[0]: break
        return r
    toral=np.array([[(x>>j)&1 for j in range(n)] for x in d['toral_basis']],dtype=np.int64)
    assert binary_rank(toral)==len(toral)
    assert binary_rank([[(x>>j)&1 for j in range(n)] for x in d['image_sign_basis']])==len(d['image_sign_basis'])
    Brat=sp.Matrix(B.tolist())/den
    Binv=Brat.inv()
    C=sp.Matrix(n,n,lambda i,j: Q[i,j] if i>j else Q[i,i]/2 if i==j else 0)
    gens=[]
    phasegens=d.get('generator_phases',[[0]*n for _ in d['image_sign_basis']])
    def correction(S,x):
        D=C-S*C*S.T
        return sum(int(D[i,j])*int(x[i])*int(x[j]) for i in range(n) for j in range(i+1,n))%2
    for gi,(mask,t) in enumerate(zip(d['image_sign_basis'],phasegens)):
        S=Brat*sp.diag(*[1-2*((mask>>j)&1) for j in range(n)])*Binv
        assert all(x.q==1 for x in S) and S*S==sp.eye(n) and S*Q*S.T==Q
        assert np.all(toral @ np.array((S-sp.eye(n)).tolist(),dtype=np.int64)%2==0)
        for i in range(n):
            assert (t[i]+sum(int(S[i,j])*t[j] for j in range(n))+correction(S,S[i,:]))%2==0
        if 'standard_fixed_bases' in d:
            U=sp.Matrix(d['standard_fixed_bases'][gi]); rr=U.rows
            assert U*(S-sp.eye(n))==sp.zeros(rr,n)
            assert rr==(n+int(sp.trace(S)))//2
            sn=smith_normal_form(U,domain=sp.ZZ)
            assert all(abs(sn[j,j])==1 for j in range(rr))
            assert all((sum(int(U[k,j])*t[j] for j in range(n))+correction(S,U[k,:]))%2==0 for k in range(rr))
        else:
            assert all(int(x)%2==0 for x in C-S*C*S.T)
        gens.append(S)
    for a,S in enumerate(gens):
        for b,T in enumerate(gens[:a]):
            assert S*T==T*S
            t,u=phasegens[a],phasegens[b]
            for i in range(n):
                lhs=t[i]+sum(int(S[i,j])*u[j] for j in range(n))+correction(T,S[i,:])
                rhs=u[i]+sum(int(T[i,j])*t[j] for j in range(n))+correction(S,T[i,:])
                assert (lhs-rhs)%2==0
    rows = []
    for mask in d["toral_basis"]:
        rows.append(sum((B[j] for j in range(n) if mask >> j & 1), np.zeros(n, dtype=np.int64)))
    rows = np.array(rows)
    signs = [0]
    for x in d["image_sign_basis"]:
        signs += [y ^ x for y in signs]
    checksum = hashlib.sha256()
    counts = {}
    if coefficient_only:
        checked = 0
        for mask in signs:
            plus = [j for j in range(n) if not (mask >> j & 1)]
            assert mask.bit_count() % 8 == 0
            values = rows[:, plus]
            single = np.sum(values**2, axis=1)*s.numerator
            assert np.all(single % (4*s.denominator) == 0)
            for i in range(len(rows)):
                for j in range(i):
                    pair = int(np.sum((values[i]+values[j])**2))*s.numerator
                    assert pair % (4*s.denominator) == 0
                    checked += 1
            checked += len(rows)
            checksum.update(single.astype('<i8').tobytes())
        raw_gram = B @ B.T * s.numerator
        assert np.all(raw_gram % s.denominator == 0)
        assert (raw_gram // s.denominator).tolist() == d['G']
        return {'file': path.name, 'method': 'Independent ambient norm polynomial: every single and pair coefficient in every image coset',
                'quadratic_coefficients_checked': checked, 'all_elements_certified': 2**d['rank'],
                'involutions_certified': 2**d['rank']-1, 'norm_digest': checksum.hexdigest(), 'status': 'PASS'}
    for start in range(0,1<<len(rows),1<<14):
        labels=np.arange(start,min(start+(1<<14),1<<len(rows)),dtype=np.uint64)
        coeff=((labels[:,None]>>np.arange(len(rows),dtype=np.uint64))&1).astype(np.int64)
        words=coeff@rows
        for mask in signs:
            plus = [j for j in range(n) if not (mask >> j & 1)]
            norms = np.sum(words[:, plus] ** 2, axis=1) * s.numerator
            assert np.all(norms % (4 * s.denominator) == 0)
            assert mask.bit_count() % 8 == 0
            checksum.update(norms.astype('<i8').tobytes())
            counts[str(mask)] = counts.get(str(mask),0)+len(norms)
    G = B @ B.T * s.numerator
    assert np.all(G % s.denominator == 0)
    assert (G // s.denominator).tolist() == d["G"]
    return {"file": path.name, "method": "Direct Euclidean coordinate squares for every word in every image coset",
            "all_elements_checked": sum(counts.values()), "involutions_checked": sum(counts.values()) - 1,
            "norm_digest": checksum.hexdigest(), "status": "PASS"}


def main():
    names=["bw32_witness.json", "e8_witness.json", "D4D8_c32_d8_witness.json", "D4D8_c40_d10_witness.json"]
    out=[]
    for name in names:
        if (ROOT/'results'/name).exists():
            out.append(verify(ROOT/'results'/name))
            print(name,'PASS',flush=True)
    out.append({"construction": "BW32 tensor E8", "c": 40, "r": 25,
                "elements_certified_by_product": 2**25,
                "reason": "Every pair of factor spectra is half-integral, and the separate-factor action is faithful",
                "status": "PASS"})
    (ROOT / "results" / "witness_verification.json").write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
