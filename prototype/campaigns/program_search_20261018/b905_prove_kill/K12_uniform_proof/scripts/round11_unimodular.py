#!/usr/bin/env python
"""Exhaust the norm-refined defect-four half-cut matrix lemma; no tuple closure."""
import hashlib
import itertools
import json
import os
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/round11'
assert os.environ.get('CONDA_DEFAULT_ENV') == 'instrMCPdev'
n = 4
pairs = [(i,j) for i in range(n) for j in range(i,n)]
def matrix(code):
    rows=[0]*n
    for k,(i,j) in enumerate(pairs):
        if code>>k&1:
            rows[i]|=1<<j
            rows[j]|=1<<i
    return tuple(rows)
def apply(A,v):
    return sum(((r&v).bit_count()%2)<<i for i,r in enumerate(A))
def mul(A,B):
    return tuple(__import__('functools').reduce(int.__xor__,(B[i] for i in range(n) if r>>i&1),0) for r in A)
def span(rows):
    out={0}
    for r in rows:
        out|={v^r for v in list(out)}
    return out
matrices=[matrix(i) for i in range(1<<len(pairs))]
lookup={A:i for i,A in enumerate(matrices)}
images=[span(A) for A in matrices]
ranks=[len(x).bit_length()-1 for x in images]
applies=[[apply(A,x) for x in range(16)] for A in matrices]
def forms(odd):
    out={}
    for h,H in enumerate(matrices):
        if odd:
            if H[0]&1 or any((H[i]>>i&1)!=(H[i]&1) for i in range(n)):
                continue
        elif any(H[i]>>i&1 for i in range(n)):
            continue
        for bits in range(1<<(n-odd)):
            qi=[(H[i]>>i&1)+2*(bits>>(i-odd)&1) if i>=odd else 0 for i in range(n)]
            Q=tuple((sum(qi[i]*(v>>i&1) for i in range(n))+2*sum((H[i]>>j&1)*(v>>i&1)*(v>>j&1) for i,j in pairs if i!=j))%4 for v in range(16))
            out[Q]=h
    return out
def orbits(odd):
    todo=forms(odd)
    gens=[tuple(v^((v>>j&1)<<i) for v in range(16)) for i in range(n) for j in range(odd,n) if i!=j]
    result=[]
    while todo:
        Q=min(todo)
        orb={Q}; queue=[Q]
        while queue:
            v=queue.pop()
            for perm in gens:
                w=tuple(v[j] for j in perm)
                if w not in orb:
                    assert w in todo
                    orb.add(w);queue.append(w)
        result.append((todo[Q],Q,len(orb)))
        for w in orb:
            del todo[w]
    return result
def groups(legal,product):
    legal=set(legal)
    found={frozenset([0])}; queue=list(found)
    while queue:
        group=queue.pop()
        for a in legal-group:
            products=[product.get((a,b),-1) for b in group]
            if -1 in products:
                continue
            extended=group|frozenset(products)
            if extended <= legal and extended not in found:
                found.add(extended);queue.append(extended)
    return sorted((sorted(g) for g in found),key=lambda x:(len(x),x))


def basis(rows):
    piv = {}
    for v in rows:
        for j in sorted(piv, reverse=True):
            if v >> j & 1:
                v ^= piv[j]
        if v:
            j = v.bit_length()-1
            for k in piv:
                if piv[k] >> j & 1:
                    piv[k] ^= v
            piv[j] = v
    return tuple(piv[j] for j in sorted(piv, reverse=True))


def symmetric_space(U):
    out = []
    for i, u in enumerate(U):
        for j in range(i, len(U)):
            v = U[j]
            A = tuple(((v if u >> k & 1 else 0) ^ (u if v >> k & 1 else 0))
                      if i != j else (u if u >> k & 1 else 0) for k in range(4))
            out.append(lookup[A])
    return out


def decompositions(W):
    words = span(W)-{0}
    spaces = {basis(s) for d in range(1, len(W))
              for s in itertools.combinations(sorted(words), d) if len(span(s)) == 1 << d}
    return [(U, V, span(symmetric_space(U)+symmetric_space(V)))
            for U in sorted(spaces) for V in sorted(spaces)
            if U < V and len(U)+len(V) == len(W) and len(basis(U+V)) == len(W)]


def finite_support_checks():
    self_dual = {}
    for length in (2, 4, 6, 8):
        spaces = {((1 << length)-1,)}
        for dim in range(1, length//2):
            following = set()
            for U in spaces:
                old = span(U)
                for v in range(1, 1 << length):
                    if v in old or v.bit_count() % 2 or any((v & u).bit_count() % 2 for u in U):
                        continue
                    following.add(basis(U+(v,)))
            spaces = following
        types = Counter()
        for U in spaces:
            words = span(U)
            pair_dim = len(basis(v for v in words if v.bit_count() == 2))
            assert pair_dim == length//2 or (length == 8 and pair_dim == 0)
            if pair_dim == 0:
                assert sorted(v.bit_count() for v in words) == [0]+[4]*14+[8]
            types['pairs' if pair_dim else 'H8'] += 1
        self_dual[length] = dict(types)
    profiles = {}
    for dim in (3, 4):
        found = []
        for mask in range(1 << ((1 << dim)-1)):
            weights = [0]+[8+8*(mask >> (s-1) & 1) for s in range(1, 1 << dim)]
            traces = [16-2*w for w in weights]
            nums = [sum((-1 if (s & x).bit_count() % 2 else 1)*traces[s]
                        for s in range(1 << dim)) for x in range(1 << dim)]
            if min(nums) < 0 or any(v % (2 << dim) for v in nums):
                continue
            mult = [v >> dim for v in nums]
            assert sum(mult) == 16
            found.append(mult)
        if dim == 3:
            assert all(sorted(x for x in v if x) in ([2]*8, [4]*4) for v in found)
        else:
            assert all(sorted(x for x in v if x) == [2]*8 for v in found)
        profiles[dim] = found
    codes = {'H8': (255, 170, 204, 240),
             'homogeneous': (170, 204, 240), 'even_four': (3, 5, 9)}
    products = {}
    for name, code in codes.items():
        length = 4 if name == 'even_four' else 8
        prod = basis(x & y for x in code for y in code)
        ann = [v for v in range(1 << length) if all((v & p).bit_count() % 2 == 0 for p in prod)]
        products[name] = {'product_basis': prod, 'annihilator': ann}
        if name == 'H8': assert ann == [0, 255]
        if name == 'homogeneous': assert all(v.bit_count() != 2 for v in ann)
        if name == 'even_four': assert ann == [0]
    # The 15-point sharp case of the degree-three odd-support lemma.
    monomials = [s for s in range(1, 16) if s.bit_count() <= 3]
    odd_support = []
    for mask in range(1 << 15):
        if all(sum(mask >> (x-1) & 1 for x in range(1, 16) if x & s == s) % 2 == 0
               for s in monomials):
            odd_support.append(mask)
    assert odd_support == [0, (1 << 15)-1]
    return {'self_dual': self_dual, 'even_multiplicity_profiles': profiles,
            'product_codes': products, 'odd_support_dimension_four': odd_support,
            'phase_rank_seven_lengths': [44, 38, 36, 32],
            'phase_rank_eight_length': 48, 'equidistant_sum': 30, 'required_divisor': 8}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    full_decomp = decompositions((1, 2, 4, 8))
    assert len(full_decomp) == 400
    records = []
    for odd in (0, 1):
        for h, Q, size in orbits(odd):
            H = matrices[h]
            legal = [a for a, A in enumerate(matrices)
                     if mul(mul(A, H), A) == matrices[0]
                     and not (ranks[a] % 2 and (not odd or 1 in images[a]))
                     and all(Q[applies[a][u]] == 2*(sum((A[i] >> i & 1)*(u >> i & 1)
                                                           for i in range(4)) % 2) for u in range(16))]
            product = {}
            for a in legal:
                for b in legal:
                    p = mul(mul(matrices[a], H), matrices[b])
                    if p == mul(mul(matrices[b], H), matrices[a]):
                        product[a, b] = lookup[tuple(x ^ y ^ z for x, y, z in zip(matrices[a], matrices[b], p))]
            all_groups = groups(legal, product)
            histogram = Counter()
            support_histogram = Counter()
            indecomp_checked = 0
            for group in all_groups:
                q = len(group).bit_length()-1
                W = basis(row for g in group for row in matrices[g])
                w = len(W)
                characteristic_in_image = 1 in span(W)
                histogram[q] += 1
                support_histogram[f'{q},{w},{int(characteristic_in_image)}'] += 1
                assert q <= 6
                if h:
                    assert q <= 3
                    if odd and q == 3:
                        assert characteristic_in_image
                if q >= 5:
                    assert h == 0 and w == 4
                    assert not any(set(group) <= S for U, V, S in full_decomp)
                    indecomp_checked += 1
                if q == 4 and w != 4:
                    assert odd and h == 0 and w == 3 and not characteristic_in_image
                    assert not any(set(group) <= S for U, V, S in decompositions(W))
                    indecomp_checked += 1
            record = {'odd': odd, 'H_code': h, 'H_rows': H, 'Q': Q,
                      'orbit_size': size, 'legal_matrices': legal, 'groups': all_groups,
                      'quotient_rank_histogram': dict(histogram),
                      'support_histogram': dict(support_histogram),
                      'indecomposable_groups_checked': indecomp_checked}
            records.append(record)
            print(json.dumps({k: record[k] for k in ('odd', 'H_code', 'orbit_size', 'quotient_rank_histogram')}), flush=True)
    proof = OUT / 'unimodular_certificate.tex'
    payload = {'round': 11, 'verdict': 'OPEN', 'KILL': False, 'full_exclusion': False,
               'status_line': 'tuples_closed=12/15',
               'theorem': 'c=32, k=12, weighted, any unimodular half-cut implies b<=8',
               'proof_path': str(proof.relative_to(ROOT)), 'proof_sha256': hashlib.sha256(proof.read_bytes()).hexdigest(),
               'normal_form_proved': False, 'complete_phase_solution': False,
               'scope': 'Complete finite matrix lemma and auxiliary identities; universal lattice and phase proof remains written.',
               'forms_before_equivalence': {'even': 1024, 'odd': 512},
               'complementary_pairs_dimension_four': len(full_decomp),
               'matrix_encoding_pairs': pairs, 'matrix_cases': records,
               'finite_support': finite_support_checks()}
    (OUT / 'unimodular_certificate.json').write_text(json.dumps(payload, indent=2)+'\n')
    print(json.dumps({'orbits': len(records), 'subgroups': sum(len(r['groups']) for r in records),
                      'status_line': payload['status_line']}))


if __name__ == '__main__':
    main()
