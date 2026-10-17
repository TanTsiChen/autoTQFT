"""Exact audit of Yu's 66 E8 families, using ADL Appendix B corrections.

Functions encode the 2A indicator, not group multiplication. Torality and
containment are sourced theorems; arithmetic checks do not replace them.
"""
import json
from pathlib import Path
from gf2 import quadratic_data, span, basis

ROOT = Path(__file__).resolve().parents[1]

def orbits(x, n):
    return int(bool(x & ((1 << n)-1)))

def qprime(x, r, s, eps, delta):
    x >>= r
    value = 0
    for _ in range(s):
        value ^= (x & 1) & ((x >> 1) & 1)
        x >>= 2
    if eps:
        value ^= x & 1
        x >>= 1
    for _ in range(1 + delta):
        a,b = x & 1, (x >> 1) & 1
        value ^= a ^ b ^ (a & b)
        x >>= 2
    return value

def embedding(q, d):
    """Find a fully verified linear isometry into the hyperbolic 8-space."""
    def H(x):
        return sum(((x >> (2*i)) & 1)*((x >> (2*i+1)) & 1) for i in range(4)) % 2
    target_q = [q(1 << i) for i in range(d)]
    target_b = [[q((1 << i) ^ (1 << j)) ^ target_q[i] ^ target_q[j]
                 for j in range(i)] for i in range(d)]
    def rec(images, used):
        i = len(images)
        if i == d:
            return images
        for v in range(1,256):
            if v in used or H(v) != target_q[i]:
                continue
            if any((H(v ^ w) ^ H(v) ^ H(w)) != target_b[i][j]
                   for j,w in enumerate(images)):
                continue
            ans = rec(images+[v], used | {v ^ w for w in used})
            if ans is not None:
                return ans
        return None
    images = rec([], {0})
    assert images is not None, (d, [q(x) for x in range(1 << d)])
    mapped = [0]
    for v in images:
        mapped += [x ^ v for x in mapped]
    assert len(set(mapped)) == 1 << d
    assert all(q(x) == H(mapped[x]) for x in range(1 << d))
    return images

def record(name, d, f, expected_A, route, **extra):
    values = [f(x) for x in range(1 << d)]
    assert values[0] == 0 and sum(values) == expected_A
    translations = [z for z in range(1 << d)
                    if all(values[x ^ z] == values[x] for x in range(1 << d))]
    coefficients = values.copy()
    for i in range(d):
        for x in range(1 << d):
            if (x >> i) & 1:
                coefficients[x] ^= coefficients[x ^ (1 << i)]
    return dict(family=name, rank=d, number_2A=sum(values),
                number_2B=(1 << d)-1-sum(values),
                translation_rank=len(basis(translations)),
                algebraic_degree=max((x.bit_count() for x,v in enumerate(coefficients) if v), default=0),
                proof_route=route, **extra)

def main():
    rows=[]
    for r in range(3):
        for s in range(4):
            f=lambda x,r=r,s=s: orbits(x >> r,s)^orbits(x >> (r+s),3)
            rows.append(record(f'F_{{{r},{s}}}',r+s+3,f,(2**s+6)*2**r,
                               'contained in F_{2,3}, translation rank 2'))
        for s in range(3):
            f=lambda x,r=r,s=s: orbits(x >> r,s)^orbits(x >> (r+s),2)
            rows.append(record(f"F'_{{{r},{s}}}",r+s+2,f,(2**s+2)*2**r,
                               'toral: t=0 in (1+t)H_4',
                               H4_embedding=embedding(f,r+s+2)))
    for eps,delta in [(0,0),(0,1),(1,0)]:
        for r in range(3):
            for s in range(3-r):
                d=eps+r+2*(delta+s)+2
                q=lambda x,r=r,s=s,eps=eps,delta=delta:qprime(x,r,s,eps,delta)
                nA=2**(d-1)+(1-eps)*(-1)**delta*2**(r+s+delta)
                emb=embedding(q,d)
                f=lambda x,q=q,d=d: (1^((x >> d)&1))*q(x & ((1 << d)-1))
                if r:
                    route='nonzero translations: Yu Proposition 8.5(3) gives translation rank r'
                elif s:
                    route='function embeds into (1+t)H_4; index-two subgroup toral'
                else:
                    route='contained in the s=1 group by Yu Sections 6.2 and 8.1; restrict its function model'
                rows.append(record(f'F_{{{eps},{delta},{r},{s}}}',d+1,f,nA,
                    route,quadratic_model_H4_embedding=emb))
                if s:
                    rows.append(record(f"F'_{{{eps},{delta},{r},{s}}}",d,q,nA,
                        'toral: t=0 in (1+t)H_4',H4_embedding=emb))
    for r in range(4):
        for s in range(3):
            f=lambda x,r=r,s=s: ((x >> r)&1)*int((x >> (r+1)) == 0)
            rows.append(record(f"F''_{{{r},{s}}}",r+s+1,f,2**r,
                "contained in F''_{3,s}, translation rank 3"))
    for r in range(6):
        rows.append(record(f"F'_{r}",r,lambda x:0,0,
                           "contained in the pure-2B F'_5"))
    assert len(rows)==66
    # Independent finite check of the Witt-index lemma, including defective
    # radicals and both Arf types, for canonical spaces of dimension <= 8.
    checks=[]
    for h in range(4):
        for arf in range(2):
            for rad in range(4):
                for defect in range(2):
                    if defect and not rad: continue
                    d=2*h+2*arf+rad
                    if d>8: continue
                    def q(x,h=h,arf=arf,rad=rad,defect=defect):
                        value=sum(((x>>(2*i))&1)*((x>>(2*i+1))&1) for i in range(h))%2
                        if arf:
                            a,b=(x>>(2*h))&1,(x>>(2*h+1))&1
                            value^=a^b^(a&b)
                        if defect: value^=(x>>(2*h+2*arf))&1
                        return value
                    w=quadratic_data([1<<i for i in range(d)],q)['max_singular_dimension']
                    for k in (1,4,8,12):
                        def extended(x,k=k,d=d,q=q):
                            return q(x&((1<<d)-1)) ^ (sum(((x>>(d+2*i))&1)*((x>>(d+2*i+1))&1) for i in range(k))%2)
                        w2=quadratic_data([1<<i for i in range(d+2*k)],extended)['max_singular_dimension']
                        assert w2==w+k
                    checks.append(dict(dimension=d,hyperbolic_pairs=h,elliptic_pairs=arf,
                                       radical=rad,defective=bool(defect),witt=w))
    out=dict(classification_source='Yu arXiv:1108.2398v2 Section 8; ADL arXiv:2303.02364 Appendix B.1',
             family_count=len(rows),families=rows,witt_extension_checks=checks,
             conclusion='Both alternatives cover all 66 families; the proof in K1_REPORT.tex excludes rank 16 on E8^3.')
    (ROOT/'results/e8_audit.json').write_text(json.dumps(out,indent=2)+'\n')
    print(f'Checked all {len(rows)} E8 families and {len(checks)} quadratic-space types.')

if __name__=='__main__': main()
