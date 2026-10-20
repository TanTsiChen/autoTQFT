"""Independent arithmetic and proof replay for one round-10 full image.

No round-10 producer is imported.  Fixed lattices are obtained by rational
nullspaces and prime saturation, not projection/duality.  Phase polynomials
are recovered by direct inverse-Gram evaluations at all weight <=2 phase
points, not by the producer's projected-norm derivative formula.  RUP is
checked by a separate solver-free unit-propagation implementation.
"""
from collections import Counter
from itertools import combinations, product
from math import lcm
from pathlib import Path
import argparse
import hashlib
import json
import os
import resource
import subprocess
import sys
import time

import numpy as np
import sympy as sp
from sympy.matrices.normalforms import hermite_normal_form

from check_rup import verify as verify_rup
from verify_round9_d9 import pack, kernel, lowbasis, rank

ROOT = Path(__file__).resolve().parents[1]
N = 40


def peak_bytes():
    result = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return result if sys.platform == 'darwin' else result*1024


def vector(word, n=N):
    return [(word >> i) & 1 for i in range(n)]


def primitive_fixed(s):
    """Integer points in the rational kernel, via exact prime saturation."""
    cols = (sp.Matrix(s)-sp.eye(N)).T.nullspace()
    if not cols:
        return sp.zeros(0,N)
    rational = sp.Matrix.hstack(*cols).T
    denominator = lcm(*[int(x.q) for x in rational])
    # SymPy's free-coordinate basis contains an identity submatrix, hence
    # the initial sublattice has index a divisor of denominator^dimension.
    identities = {tuple(rational[:,j]) for j in range(N)}
    assert all(tuple(sp.eye(len(cols))[:,i]) in identities for i in range(len(cols)))
    u = sp.Matrix(rational.rows,rational.cols,[int(denominator*x) for x in rational])
    for prime in sp.factorint(denominator):
        assert prime == 2, 'Unexpected denominator prime; do not silently skip saturation'
        while True:
            relations = kernel([pack(u[:,j]) for j in range(N)],u.rows)
            if not relations:
                break
            additions = sp.Matrix([vector(x,u.rows) for x in relations])*u/2
            assert all(x.q == 1 for x in additions)
            additions = sp.Matrix(additions.rows,additions.cols,[int(x) for x in additions])
            u = hermite_normal_form(u.col_join(additions).T).T
    assert u*sp.Matrix(s) == u
    return u


class Replay:
    def __init__(self, rec, mixed):
        source = json.loads((ROOT/'results/round6_bw40_d9.json').read_text())
        b = sp.Matrix(source['neighbour_basis'])
        self.gram_exact = b*b.T/8
        self.gram = np.array(self.gram_exact.tolist(),dtype=np.int64)
        a = b*sp.Matrix(source['frame_basis']).inv()
        self.identity = np.eye(N,dtype=np.int64)
        self.matrices = [-self.identity]
        z = np.array((4*a).tolist(),dtype=np.int64)
        q = np.array(a.inv().tolist(),dtype=np.int64)
        for g in rec['nonnegation_generators']:
            signed = z.copy()
            for j in range(N):
                if g['sign_mask'] >> j & 1:
                    signed[:,j] *= -1
            numerator = signed @ q[g['permutation'],:]
            assert np.all(numerator % 4 == 0)
            s = numerator//4
            assert np.array_equal(s @ s,self.identity)
            self.matrices.append(s)
        self.cocycle = np.tril(self.gram,-1)+np.diag(np.diag(self.gram)//2)
        self.quotient = list(map(int,mixed['phase_quotient_basis']))
        self.phase_words = [int(rec['particular'])]+self.quotient
        self.phases = [np.zeros((len(self.phase_words),N),dtype=np.int64)]
        self.phases += [np.array([vector(x >> (N*i)) for x in self.phase_words],dtype=np.int64)
                       for i in range(len(self.matrices)-1)]
        self.fixed = np.array([vector(x) for x in rec['fixed_torus_basis']],dtype=np.int64)
        self.characters = [pack(row) for row in self.fixed @ self.gram]
        self.cache = {}
        self.type_evaluations = 0

    def correction(self,s,rows):
        defect = (self.cocycle-s @ self.cocycle @ s.T) % 2
        values = np.zeros(len(rows),dtype=np.int64)
        for i in range(N):
            for j in range(i+1,N):
                if defect[i,j]:
                    values ^= (rows[:,i] & rows[:,j]) & 1
        return values

    def word(self,word):
        # Reverse the generator composition order used by the producer.
        s = self.identity.copy()
        t = np.zeros_like(self.phases[0])
        for i in reversed(range(len(self.matrices))):
            if word >> i & 1:
                gen = self.matrices[i]
                updated = (self.phases[i]+t @ gen.T) % 2
                updated[0] ^= self.correction(s,gen)
                s = gen @ s
                t = updated
        return s,t

    def model(self,word):
        if word not in self.cache:
            s,t = self.word(word)
            u = primitive_fixed(s)
            if u.rows:
                inverse = (u*self.gram_exact*u.T).inv()
                denominator = lcm(*[int(x.q) for x in inverse])
                numerator = np.array((denominator*inverse).tolist(),dtype=np.int64)
                ui = np.array(u.tolist(),dtype=np.int64)
                correction = self.correction(s,ui)
                assert u.rows*u.rows*max(1,int(np.max(np.abs(numerator)))) < 2**60
            else:
                denominator = 1
                numerator = np.zeros((0,0),dtype=np.int64)
                ui = np.zeros((0,N),dtype=np.int64)
                correction = np.zeros(0,dtype=np.int64)
            self.cache[word] = s,t,ui,correction,denominator,numerator
        return self.cache[word]

    def values(self,word,phases):
        s,t,u,correction,denominator,inverse = self.model(word)
        rows = np.array([vector(p) for p in phases],dtype=np.int64)
        char = (rows @ u.T+correction) % 2
        numerator = (N-len(u))*denominator+2*np.sum((char @ inverse)*char,axis=1)
        assert np.all(numerator % (4*denominator) == 0)
        self.type_evaluations += len(phases)
        return (numerator//(4*denominator)) % 2

    def polynomial(self,word):
        _,t,_,_,_,_ = self.model(word)
        phase = pack(t[0])
        changes = [pack(row) for row in t[1:]]
        samples = [phase]+[phase^v for v in changes]
        pairs = list(combinations(range(len(changes)),2))
        samples += [phase^changes[i]^changes[j] for i,j in pairs]
        values = self.values(word,samples)
        result = int(values[0])
        for i in range(len(changes)):
            result |= int(values[1+i]^values[0]) << (1+i)
        for index,(i,j) in enumerate(pairs,1+len(changes)):
            result |= int(values[index]^values[1+i]^values[1+j]^values[0]) << index
        return result,phase,changes


def check_cnf(path,dimension,polynomials):
    actual = []
    variables = None
    count = None
    for line in path.read_text().splitlines():
        if line.startswith('p '):
            _,_,variables,count = line.split()
            variables,count = int(variables),int(count)
        elif line and not line.startswith('c'):
            row = list(map(int,line.split()))
            assert row[-1] == 0
            actual.append(tuple(sorted(row[:-1])))
    assert len(actual) == count
    used = set()
    for p in polynomials:
        used.update(i for i in range(1,p.bit_length()) if p >> i & 1)
    terms = {i+1:i+1 for i in range(dimension)}
    next_var = dimension
    expected = []
    for index,(i,j) in enumerate(combinations(range(dimension),2),1+dimension):
        if index in used:
            next_var += 1
            terms[index] = next_var
            a,b,y = i+1,j+1,next_var
            # Minimal truth-table CNF for y <=> (a AND b).
            expected += [(-y,a),(-y,b),(y,-a,-b)]
    for p in polynomials:
        inputs = [v for i,v in terms.items() if p >> i & 1]
        if not inputs:
            if p & 1:
                expected.append(())
            continue
        current = inputs[0]
        for other in inputs[1:]:
            next_var += 1
            for a,b,y in product((0,1),repeat=3):
                if y != (a^b):
                    expected.append(tuple(v if not bit else -v for v,bit in zip((current,other,next_var),(a,b,y))))
            current = next_var
        expected.append((current if p & 1 else -current,))
    assert variables == next_var
    assert Counter(actual) == Counter(tuple(sorted(row)) for row in expected)


def main():
    assert Path(os.environ.get('CONDA_PREFIX','')).name == 'instrMCPdev'
    parser = argparse.ArgumentParser()
    parser.add_argument('--class-index',required=True,type=int)
    parser.add_argument('--python-rup',action='store_true',help='Use the slower reference proof checker')
    args = parser.parse_args()
    started = time.monotonic()
    index = args.class_index
    full = json.loads((ROOT/'results/round9_d9_full_images.json').read_text())
    rec = next(r for r in full['records'] if r['class_index']==index and r['section_index']==0)
    paths = [ROOT/'results'/f'round10_d9_{kind}_{index}_0.json' for kind in ('mixed','anomaly','sat')]
    mixed,anomaly,sat = [json.loads(path.read_text()) for path in paths]
    for record in (mixed,anomaly,sat):
        for name,digest in record['source_sha256'].items():
            assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest() == digest
    engine = Replay(rec,mixed)
    f = len(rec['fixed_torus_basis'])
    full_basis = list(map(int,rec['homogeneous_basis']))
    translations = [c << (N*i) for i in range(rec['lattice_image_rank']-1) for c in engine.characters]
    conjugations = [sum(pack(s[:,j]+engine.identity[:,j]) << (N*i)
                        for i,s in enumerate(engine.matrices[1:])) for j in range(N)]
    discarded = list(map(int,mixed['discarded_phase_basis']))
    assert rank(discarded) == rank(translations+conjugations) == rank(discarded+translations+conjugations)
    assert rank(discarded+engine.quotient) == len(discarded)+len(engine.quotient) == len(full_basis)
    assert rank(full_basis+discarded+engine.quotient) == len(full_basis)
    gram = engine.fixed @ engine.gram @ engine.fixed.T
    assert np.all(gram % 2 == 0) and np.all(np.diag(gram) % 4 == 0)
    assert all(np.all((engine.fixed @ s-engine.fixed) % 2 == 0) for s in engine.matrices)
    mixed_words = [sum(1 << i for i in inds) for degree in (1,2)
                   for inds in combinations(range(rec['lattice_image_rank']),degree)]
    for number,word in enumerate(mixed_words,1):
        s,t,_,_,_,_ = engine.model(word)
        phase = pack(t[0])
        changes = [pack(row) for row in t[1:]]
        samples = [phase]+[phase^v for v in changes]
        baseline = engine.values(word,samples)
        for character in engine.characters:
            shifted = engine.values(word,[x^character for x in samples])
            assert np.array_equal(baseline,shifted), ('mixed',index,word,character)
        pair_samples = [phase^a^b for a,b in combinations(engine.characters,2)]
        assert np.all(engine.values(word,pair_samples) == baseline[0])
        if number % 60 == 0:
            print(index,'independent mixed words',number,'/',len(mixed_words),flush=True)
    expected_words = [sum(1 << i for i in inds) for degree in (1,2,3)
                      for inds in combinations(range(rec['lattice_image_rank']),degree)]
    assert [r['image_word'] for r in anomaly['records']] == expected_words
    selected = sat['selected_polynomial_record_indices']
    polynomials = []
    for number,i in enumerate(selected,1):
        r = anomaly['records'][i]
        p,phase,changes = engine.polynomial(r['image_word'])
        assert p == int(r['polynomial'])
        assert phase == r['phase_particular'] and changes == r['phase_variations']
        polynomials.append(p)
        if number % 30 == 0:
            print(index,'independent phase polynomials',number,'/',len(selected),flush=True)
    cnf = ROOT/'results'/f'round10_d9_sat_{index}_0.cnf'
    proof = cnf.with_suffix('.rup')
    check_cnf(cnf,len(engine.quotient),polynomials)
    print(index,'arithmetic PASS; checking RUP proof',flush=True)
    if args.python_rup:
        proof_result = verify_rup(cnf,proof)
    else:
        executable = ROOT/'results/round10_check_rup'
        assert executable.exists(), 'Compile scripts/check_rup.cpp first, or pass --python-rup'
        checked = subprocess.run([str(executable),str(cnf),str(proof)],check=True,capture_output=True,text=True)
        proof_result = json.loads(checked.stdout)
        proof_result['checker_source_sha256'] = hashlib.sha256((ROOT/'scripts/check_rup.cpp').read_bytes()).hexdigest()
        child_peak = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
        if sys.platform != 'darwin':
            child_peak *= 1024
        assert child_peak < 3*1024**3
        proof_result['checker_maximum_resident_set_bytes'] = child_peak
    result = dict(class_index=index,section_index=0,status='PASS_NO_ANOMALY_FREE_FULL_IMAGE_LIFT',
                  any_rank_full_image_anomaly_free_lift_exists=False,
                  fixed_torus_is_free_anomaly_radical_for_every_phase=True,
                  phase_quotient_dimension=len(engine.quotient),mixed_image_words_verified=len(mixed_words),
                  phase_polynomials_independently_verified=len(polynomials),
                  inverse_gram_type_evaluations=engine.type_evaluations,
                  full_image_cubic_words_produced=len(expected_words),
                  full_cubic_words_all_independently_replayed=False,
                  proof=proof_result,proper_subimages_excluded=False,full_branch_closed=False,
                  elapsed_seconds=time.monotonic()-started,maximum_resident_set_bytes=peak_bytes(),
                  source_sha256={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
                                 for p in paths+[cnf,proof,ROOT/'results/round9_d9_full_images.json',ROOT/'results/round6_bw40_d9.json']})
    assert peak_bytes() < 3*1024**3
    output = ROOT/'results'/f'round10_d9_verification_{index}_0.json'
    output.write_text(json.dumps(result,indent=2)+'\n')
    print(index,result['status'],'seconds',round(result['elapsed_seconds'],1),'MiB',round(peak_bytes()/2**20,1),flush=True)


if __name__ == '__main__':
    main()
