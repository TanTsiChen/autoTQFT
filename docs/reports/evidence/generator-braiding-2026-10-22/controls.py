"""Bounded original-basis/adverse controls for an experimental R method.

No new category or novelty is asserted. The known H27 reference uses vector
space flips on the previously qualified representation splitting maps, not
the hexagon reconstruction. Temporary consumers/proofs are removed on exit.
"""
from contextlib import redirect_stdout
from copy import deepcopy
from functools import cache
from io import StringIO
from itertools import product
import json
import os
from pathlib import Path
import resource
import runpy
import sys
import tempfile
import time
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from sympy.polys.matrices import DomainMatrix as DM
from sympy.polys.matrices.exceptions import DMNonInvertibleMatrixError

from autotqft.backends import exact_algebraic as ALG
from autotqft.completion import hexagon, tensor_basis as TENSOR
from autotqft.search.programs.method_development import kit
from autotqft.verification.category_test import field_a4
from method import reconstruct, reconstruct_from_pairs


# Explicit summand witnesses for these controls, not a generation/search tool.
# The method checks each step against the supplied N and already reached labels.
H27_STEPS = {
    g: [(other,g,g)] + [(f"L{i}{j}",g,other)
                       for i,j in product(range(3),repeat=2) if i or j]
    for g,other in (("X1","X2"),("X2","X1"))
}
A4_STEPS = [("1p","3","3"),("1pp","3","3")]


@cache
def h27():
    """Reuse the old known-group constructor, capturing its splitting maps."""
    reference = {}

    def recouple(labels, dimensions, maps, fusion, K, **kwargs):
        # The old method still makes exactly its original NF. The held-out R
        # comes from a separate concrete flip on full representation spaces.
        encode = kwargs["encode"]
        for a,b in product(labels[1:], repeat=2):
            da,db = dimensions[a], dimensions[b]
            flip = DM.from_dok({(j*da+i,i*db+j):K.one
                               for i,j in product(range(da),range(db))}, (da*db,da*db), K)
            for c in labels:
                n = fusion.get((a,b,c),0)
                if not n:
                    continue
                left = DM.hstack(*(TENSOR.column(t) for t in maps[a,b,c]))
                right = DM.hstack(*(TENSOR.column(t*flip) for t in maps[b,a,c]))
                changed = TENSOR.basis_change(right,left).transpose().to_list()
                for i,j in product(range(n),repeat=2):
                    reference["|".join((a,b,c,str(i+1),str(j+1)))] = encode(changed[i][j])
        return TENSOR.recouple(labels, dimensions, maps, fusion, K, **kwargs)

    proxy = SimpleNamespace(**{k:getattr(TENSOR,k) for k in
        ("kronecker","reynolds_basis")},recouple=recouple)
    helper = SimpleNamespace(exact_algebraic=lambda:ALG, tensor_basis=lambda:proxy,
                             presentation=kit.presentation)
    source = Path(__file__).parents[1]/"multiplicity-three-tools-2026-10-19/method.py"
    with patch.dict(sys.modules,{"autotqft_method_kit":helper}), redirect_stdout(StringIO()):
        spec = runpy.run_path(str(source))["construct"]({"order":27})
    return dict(spec,R=reference)


def exact(spec):
    decoder = ALG.LiteralDecoder(spec.get("coefficient_field"))
    def decode(table, count):
        return {tuple(k.split("|")[:count])+tuple(map(int,k.split("|")[count:])):
                decoder(v) for k,v in spec[table].items()}
    F,R = decode("F",6),decode("R",3)
    field = ALG.Field([*F.values(),*R.values()])
    return field.K, {tuple(row[:3]):row[3] for row in spec["N"]}, \
        {k:field(v) for k,v in F.items()}, {k:field(v) for k,v in R.items()}


def braided_h27():
    """A nonsymmetric grade-bicharacter twist, not a new category claim."""
    spec=h27()
    K,N,_,R=exact(spec)
    grade=lambda a: int(a[1:]) if a.startswith('X') else 0
    assert all((grade(a)+grade(b)-grade(c))%3==0 for a,b,c in N)
    phase=K.unit
    assert phase!=K.one and phase**3==K.one
    for a,b,c in product(range(3),repeat=3):
        assert phase**(a*((b+c)%3))==phase**(a*b)*phase**(a*c)
        assert phase**(((a+b)%3)*c)==phase**(a*c)*phase**(b*c)
    changed={k:phase**(grade(k[0])*grade(k[1]))*v for k,v in R.items()}
    # The X1 self-braid squared is not identity; a symmetric-only control
    # cannot test this distinction. Invertible degree-zero objects remain
    # transparent, so this example is not a UMTC.
    n=N['X1','X1','X2']
    block=DM([[changed['X1','X1','X2',i+1,j+1] for j in range(n)]
              for i in range(n)],(n,n),K)
    assert block*block!=DM.eye(n,K)
    return dict(spec,R={'|'.join(map(str,k)):ALG.serialize(v,field=K) for k,v in changed.items()})


def recover(spec, generators, steps, *, copy=1):
    K,N,F,R = exact(spec)
    seeds = {k:v for k,v in R.items() if k[1] in generators}
    started = time.monotonic()
    answer = reconstruct(spec["labels"],spec["unit"],N,F,seeds,generators,steps,K,copy=copy)
    assert answer == R
    return dict(rank=len(spec["labels"]),max_multiplicity=max(N.values()),
                generators=generators,copy=copy,seed_R=len(seeds),complete_R=len(answer),
                steps=steps,all_held_out_equal=True,seconds=time.monotonic()-started)


def gauge(spec):
    """Non-diagonal vertex-basis change on every nonunit multiplicity > 1 space."""
    K,N,F,R = exact(spec)
    unit, labels = spec["unit"],spec["labels"]
    @cache
    def U(a,b,c):
        size = N.get((a,b,c),0)
        values = {(i,i):K.one for i in range(size)}
        if unit not in (a,b):
            values.update({(i,i+1):K.one for i in range(size-1)})
        return DM.from_dok(values,(size,size),K)
    new_F = {}
    for a,b,c,d in sorted({k[:4] for k in F}):
        left=[(e,i,j) for e in labels for i in range(1,N.get((a,b,e),0)+1)
              for j in range(1,N.get((e,c,d),0)+1)]
        right=[(f,k,l) for f in labels for k in range(1,N.get((b,c,f),0)+1)
               for l in range(1,N.get((a,f,d),0)+1)]
        def change(paths,first,second):
            return DM([[K.zero if x!=y else
                        U(*first(x)).to_list()[i-1][k-1]*U(*second(x)).to_list()[j-1][l-1]
                        for y,k,l in paths] for x,i,j in paths],(len(paths),len(paths)),K)
        L=change(left,lambda e:(a,b,e),lambda e:(e,c,d))
        B=change(right,lambda f:(b,c,f),lambda f:(a,f,d))
        block=DM([[F[a,b,c,d,e,f,i,j,k,l] for f,k,l in right]
                  for e,i,j in left],(len(left),len(right)),K)
        values=(L*block*B.inv()).to_list()
        new_F.update({(a,b,c,d,e,f,i,j,k,l):values[row][col]
                      for row,(e,i,j) in enumerate(left)
                      for col,(f,k,l) in enumerate(right)})
    new_R={}
    for a,b,c in sorted({k[:3] for k in R}):
        n=N[a,b,c]
        matrix=DM([[R[a,b,c,i+1,j+1] for j in range(n)] for i in range(n)],(n,n),K)
        values=(U(a,b,c)*matrix*U(b,a,c).inv()).to_list()
        new_R.update({(a,b,c,i+1,j+1):values[i][j] for i,j in product(range(n),repeat=2)})
    encode=lambda table:{"|".join(map(str,k)):ALG.serialize(v,field=K) for k,v in table.items()}
    return dict(spec,F=encode(new_F),R=encode(new_R))


def residuals(spec,R):
    """All selected-tool hexagons, both orientations; no success from a subset."""
    K,N,F,_=exact(spec)
    labels,unit=spec["labels"],spec["unit"]
    inverse={}
    for a,b,c in sorted({k[:3] for k in R}):
        n=N[a,b,c]
        values=DM([[R[a,b,c,i+1,j+1] for j in range(n)] for i in range(n)],(n,n),K).inv().to_list()
        inverse.update({(a,b,c,i+1,j+1):values[i][j] for i,j in product(range(n),repeat=2)})
    def value(table,key):
        if table!='F':
            return K.convert(int(key[3]==key[4])) if unit in key[:2] else \
                (R if table=='R' else inverse)[key]
        a,b,c,d,e,f,i,j,k,l=key
        if a==unit: return K.convert(int(e==b and f==d and j==k))
        if b==unit: return K.convert(int(e==a and f==c and j==l))
        if c==unit: return K.convert(int(e==d and f==b and i==l))
        return F[key]
    counts=[]
    for inv in (False,True):
        count,nonzero=0,0
        for coordinate in hexagon.hexagon_coordinates(labels,N):
            residual=K.zero
            for sign,terms in hexagon.hexagon_terms(labels,N,coordinate,inverse=inv):
                term=K.convert(sign)
                for table,key in terms: term*=value(table,key)
                residual+=term
            count+=1
            nonzero+=bool(residual)
        counts.append(dict(equations=count,nonzero=nonzero))
    return counts


class Controls(unittest.TestCase):
    def test_complete_multiplicity_three(self):
        for generator in ("X1","X2"):
            for copy in (1,3):
                recover(h27(),[generator],H27_STEPS[generator],copy=copy)

    def test_nondiagonal_basis(self):
        recover(gauge(h27()),["X1"],H27_STEPS["X1"],copy=3)
        _,spec=field_a4()
        recover(gauge(spec),["3"],A4_STEPS,copy=2)

    def test_nonsymmetric_braiding(self):
        changed=braided_h27()
        recover(changed,['X1'],H27_STEPS["X1"],copy=3)
        _,_,_,R=exact(changed)
        self.assertTrue(all(row['nonzero']==0 for row in residuals(changed,R)))

    def test_two_generators_and_ordered_braiding(self):
        labels=['0','a','b','c']
        N=[(a,b,labels[i^j],1) for i,a in enumerate(labels) for j,b in enumerate(labels)]
        F={kit.fkey(labels[a],labels[b],labels[c],labels[a^b^c],labels[a^b],labels[b^c],1,1,1,1):
           kit.integer(1) for a,b,c in product(range(1,4),repeat=3)}
        R={kit.rkey(labels[a],labels[b],labels[a^b],1,1):kit.integer((-1)**((a&1)*(b>>1)))
           for a,b in product(range(1,4),repeat=2)}
        spec=kit.presentation(labels,'0',N,F,R,indexing='multiplicity@v2')
        self.assertNotEqual(R['a|b|c|1|1'],R['b|a|c|1|1'])
        self.assertEqual(recover(spec,['a','b'],[('c','a','b')])['complete_R'],9)
        _,_,_,exact_R=exact(spec)
        self.assertTrue(all(row['nonzero']==0 for row in residuals(spec,exact_R)))

    def test_missing_zero_and_extra_seed(self):
        _,spec=field_a4()
        K,N,F,R=exact(spec)
        seeds={k:v for k,v in R.items() if k[1]=="3"}
        steps=A4_STEPS
        zero=next(k for k,v in seeds.items() if not v)
        missing=dict(seeds); del missing[zero]
        extra=dict(seeds); extra[next(k for k in R if k[1]!='3')]=K.zero
        for invalid in (missing,extra):
            with self.assertRaisesRegex(ValueError,'missing or extra'):
                reconstruct(spec['labels'],spec['unit'],N,F,invalid,['3'],steps,K)

    def test_nongenerating_and_singular_F(self):
        _,spec=field_a4()
        K,N,F,R=exact(spec)
        seeds={k:v for k,v in R.items() if k[1]=='3'}
        steps=A4_STEPS
        with self.assertRaisesRegex(ValueError,'reach all'):
            reconstruct(spec['labels'],spec['unit'],N,F,seeds,['3'],[],K)
        changed={k:(K.zero if k[:4]==('3','3','3','3') else v) for k,v in F.items()}
        with self.assertRaises(DMNonInvertibleMatrixError):
            reconstruct(spec['labels'],spec['unit'],N,changed,seeds,['3'],steps,K)

    def test_missing_F_and_invalid_generation(self):
        _,spec=field_a4()
        K,N,F,R=exact(spec)
        seeds={k:v for k,v in R.items() if k[1]=='3'}
        steps=A4_STEPS
        missing={k:v for k,v in F.items() if k[:3]!=('3','3','3')}
        with self.assertRaises(KeyError):
            reconstruct(spec['labels'],spec['unit'],N,missing,seeds,['3'],steps,K)
        with self.assertRaisesRegex(ValueError,'invalid generation'):
            reconstruct(spec['labels'],spec['unit'],N,F,seeds,['3'],[('1p','1p','3')],K)
        invalid=dict(N); invalid['3','1p','3']=2
        with self.assertRaisesRegex(ValueError,'commutative'):
            reconstruct(spec['labels'],spec['unit'],invalid,F,seeds,['3'],steps,K)

    def test_incompatible_seed_not_acceptance(self):
        _,spec=field_a4()
        K,N,F,R=exact(spec)
        seeds={k:v for k,v in R.items() if k[1]=='3'}
        # Nonzero global scaling leaves each supplied seed block invertible.
        seeds={k:2*v for k,v in seeds.items()}
        result=reconstruct(spec['labels'],spec['unit'],N,F,seeds,['3'],
                           A4_STEPS,K)
        self.assertTrue(any(row['nonzero'] for row in residuals(spec,result)))


def consumer(seed_scope='side'):
    """Actual confined construction -> fresh full proof -> cold consumer/reuse."""
    from autotqft.dshworker import Worker
    from autotqft.evidence import category_record as RECORD
    from autotqft.realization.category_input import export_category_input
    from autotqft.search import candidate as CANDIDATE, execution as EXECUTION
    from autotqft.verification import category as VERIFY

    start=time.monotonic()
    base=h27()
    positive=[recover(base,[g],H27_STEPS[g],copy=c) for g,c in
              (("X1",1),("X1",3),("X2",1),("X2",3))]
    # Qualify the actual full consumer on a nonsymmetric, non-diagonal input,
    # so braiding success cannot rely only on the representation flip.
    mixed=gauge(braided_h27())
    positive.append(recover(mixed,["X1"],H27_STEPS["X1"],copy=3))
    partial=deepcopy(mixed)
    partial['R']={k:v for k,v in partial['R'].items() if k.split('|')[1]=='X1'
                  and (seed_scope=='side' or k.split('|')[0]=='X1')}
    parameters={'generators':['X1'],'steps':positive[-1]['steps'],'copy':3,
                'seed_scope':seed_scope}
    source=Path(__file__).with_name('method.py').read_text(encoding='utf-8')
    statement={
        'subject':f'Generator-{seed_scope} R completion on complete supplied NF',
        'assumptions':['Strict unit and source-row F/R bases',
                       'Exact field arithmetic and complete supplied F',
                       f'Specified generation steps and generator-{seed_scope} R values'],
        'theorem_dependencies':[],
        'input_domain':{'description':'Rank11 multiplicity3 grade-twisted representation control',
                        'parameter_schema':{'type':'object'}},
        'output_profile':'complete-exact-nfr-presentation@v1','max_rank':11,
        'intended_benefit':'Determine dependent R coordinates without a joint nonlinear solve; not validity or novelty',
    }
    with tempfile.TemporaryDirectory(prefix='generator-braiding-') as temporary:
        root=Path(temporary)
        worker=Worker(root/'method','method-development')
        receiver=Worker(root/'reuse','method-development')
        try:
            def call(owner,verb,params):
                answer=owner.dispatch('method-development.'+verb,params)
                owner.checkpoint()
                return answer
            (worker.run_root/'partial.json').write_text(json.dumps(partial),encoding='utf-8')
            call(worker,'propose_method',{'name':'generator-braiding','statement':statement,
                'python_source':source,'rationale':'Hexagons determine dependent blocks; only the complete verifier can accept.'})
            run_start=time.monotonic()
            attempt=call(worker,'run_method',{'name':'generator-braiding','slots':1,
                'parameters':[parameters],'input_files':{'partial.json':{'input_path':'partial.json'}}})
            assert len(attempt['candidates'])==1, attempt
            generated=json.loads(Path(CANDIDATE.resolve_file(worker.run_root,
                            attempt['candidates'][0]['artifact'])).read_bytes())
            _,_,generated_F,generated_R=exact(generated)
            _,_,expected_F,expected_R=exact(mixed)
            assert generated_F==expected_F and generated_R==expected_R
            completion_seconds=time.monotonic()-run_start
            print('complete R recovered in confinement; starting full independent native NFR verification',
                  file=sys.stderr,flush=True)
            with patch.object(EXECUTION,'resolve_parameter',side_effect=AssertionError('supplied data invoked completion')):
                verified=call(worker,'validate',{'candidate_record_id':attempt['candidates'][0]['candidate_record_id']})
            assert verified['verification_outcome']=='PROVED',verified
            assert verified['identity']['status']=='not_computed'
            proof=worker.run_root/verified['complete_verification_root']
            record=RECORD.reopen(proof/RECORD.FILE)
            with patch('subprocess.Popen',side_effect=AssertionError('cold read launched mathematics')):
                exported=export_category_input(proof)
            assert exported['complete_presentation']==generated
            assert exported['presentation_summary']['completeness']=='complete_N_F_R'
            verification_seconds=time.monotonic()-run_start-completion_seconds
            with patch.dict(os.environ,{'AUTOTQFT_METHOD_ROOTS':str(worker.run_root)}):
                reused=call(receiver,'apply_method',{'method_root':'method','name':'generator-braiding',
                    'version':1,'slots':1,'parameters':[parameters],
                    'input_files':{'partial.json':{'method_root':'method','input_path':'partial.json'}}})
            assert len(reused['candidates'])==1,reused
            reused_spec=json.loads(Path(CANDIDATE.resolve_file(receiver.run_root,
                                reused['candidates'][0]['artifact'])).read_bytes())
            assert reused_spec==generated
        finally:
            worker.close()
            receiver.close()
    print('positive verification/cold receiving/reuse finished; checking incompatible-seed countercontrol',
          file=sys.stderr,flush=True)
    _,small=field_a4()
    K,N,F,R=exact(small)
    seeds={k:2*v for k,v in R.items() if k[1]=='3'
           and (seed_scope=='side' or k[0]=='3')}
    operation=reconstruct_from_pairs if seed_scope=='pairs' else reconstruct
    bad_R=operation(small['labels'],small['unit'],N,F,seeds,['3'],
        A4_STEPS,K)
    adverse=residuals(small,bad_R)
    bad=dict(small,R={'|'.join(map(str,k)):ALG.serialize(v,field=K) for k,v in bad_R.items()})
    rejected=VERIFY.verify(json.dumps(bad).encode(),braided=True,deadline=time.monotonic()+120)
    assert rejected.outcome=='DISPROVED',rejected.checks
    assert 'hex' in rejected.checks[-1]['detail'].lower(),rejected.checks
    return dict(scope='Known construction with nonsymmetric braiding; not novelty, UMTC, general completion or speedup',
        controls=positive,full_checks=record.checks,adverse_full_checks=rejected.checks,
        incompatible_seed_hexagons=adverse,complete_F_coordinates=len(generated_F),
        seed_scope=seed_scope,seed_R_coordinates=len(partial['R']),complete_R_coordinates=len(generated_R),
        confined_completion_seconds=completion_seconds,verification_and_cold_read_seconds=verification_seconds,
        reuse='original recorded source and inputs; identical complete output, no duplicate verification',
        cold_consumer='full N/F/R unchanged; no constructor/subprocess/identity',
        temporary_material='partial staging, two histories and duplicate proof removed on exit',
        model_invocations=0,total_seconds=time.monotonic()-start,
        peak_parent_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*(1 if sys.platform=='darwin' else 1024))


if __name__=='__main__':
    if sys.argv[1:]==['--consumer']:
        print(json.dumps(consumer(),indent=2),flush=True)
    elif sys.argv[1:]==['--pair-consumer']:
        print(json.dumps(consumer('pairs'),indent=2),flush=True)
    else:
        unittest.main()
