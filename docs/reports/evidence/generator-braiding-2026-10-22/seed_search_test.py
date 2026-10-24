"""No-seed controls; native acceptance remains an independent caller."""
from copy import deepcopy
from itertools import product
import json
from pathlib import Path
import resource
import signal
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

from sympy import I, QQ, AlgebraicNumber, groebner, sqrt
from sympy.polys.rings import ring
from sympy.polys.matrices import DomainMatrix as DM

from autotqft.backends import exact_algebraic as ALG
from autotqft.search.programs.method_development import kit
from autotqft.verification.category_test import field_a4, field_gauged_z3
from autotqft.completion.hexagon import hexagon_coordinates, hexagon_terms
from controls import A4_STEPS, H27_STEPS, braided_h27, exact, gauge, h27, residuals
from method import fixed_inverse, reconstruct_from_pairs
from seed_search import (eliminate_linear, polynomial_expression,
                         reverse_hexagon_blocks, search)


def field_control():
    """Preserve the existing exact gauged C3 fixture, changing only indexing."""
    spec=deepcopy(field_gauged_z3())
    spec['indexing']='multiplicity@v2'
    spec['F']={key+'|1|1|1|1':value for key,value in spec['F'].items()}
    spec['R']={key+'|1|1':value for key,value in spec['R'].items()}
    return spec


class ReverseHexagonTest(unittest.TestCase):
    def data(self,spec,arbitrary=False,singular=False):
        K,N,F,R=exact(spec)
        labels,unit=spec['labels'],spec['unit']
        if arbitrary:
            R={key:K.convert(2+key[3]+labels.index(key[0])+2*labels.index(key[1])
                            if key[3]==key[4] else int(key[3]<key[4])) for key in R}
        if singular:
            R={key:K.zero for key in R}
        inverse={}
        if not singular:
            for a,b,c in {key[:3] for key in R}:
                n=N[a,b,c]
                block=DM([[R[a,b,c,i+1,j+1] for j in range(n)] for i in range(n)],(n,n),K)
                entries=block.inv().to_list()
                inverse.update({(a,b,c,i+1,j+1):entries[i][j] for i,j in product(range(n),repeat=2)})

        def value(table,key):
            if table!='F':
                return K.convert(int(key[3]==key[4])) if unit in key[:2] else \
                    (R if table=='R' else inverse)[key]
            a,b,c,d,e,f,i,j,k,l=key
            if a==unit: return K.convert(int(e==b and f==d and j==k))
            if b==unit: return K.convert(int(e==a and f==c and j==l))
            if c==unit: return K.convert(int(e==d and f==b and i==l))
            return F[key]
        return K,N,value

    def test_full_matrix_identity_against_inverse_braiding_contractions(self):
        # Arbitrary invertible, generally noncoherent R makes this stronger
        # than agreement on zero residuals of a few positive categories.
        for spec in (gauge(field_a4()[1]),field_control()):
            K,N,value=self.data(spec,arbitrary=True)
            labels=spec['labels']
            n=lambda a,b,c:N.get((a,b,c),0)
            inverse_residual={}
            for coordinate in hexagon_coordinates(labels,N):
                residual=K.zero
                for sign,terms in hexagon_terms(labels,N,coordinate,inverse=True):
                    term=K.convert(sign)
                    for table,key in terms: term*=value(table,key)
                    residual+=term
                inverse_residual[coordinate]=residual
            checked=nonzero=0
            for (a,b,c,d),actual in reverse_hexagon_blocks(labels,N,value,K):
                start=[(e,i,j) for e in labels for i in range(1,n(c,a,e)+1)
                       for j in range(1,n(e,b,d)+1)]
                end=[(g,k,l) for g in labels for k in range(1,n(b,c,g)+1)
                     for l in range(1,n(a,g,d)+1)]
                first=[(f,s,t) for f in labels for s in range(1,n(a,b,f)+1)
                       for t in range(1,n(c,f,d)+1)]
                second=[(f,s,v) for f in labels for s in range(1,n(a,b,f)+1)
                        for v in range(1,n(f,c,d)+1)]
                A=DM([[value('F',(c,a,b,d,e,f,i,j,s,t)) for f,s,t in first]
                      for e,i,j in start],(len(start),len(first)),K)
                B=DM([[value('F',(a,b,c,d,f,g,s,v,k,l)) for g,k,l in end]
                      for f,s,v in second],(len(second),len(end)),K)
                D=DM([[value('R',(f,c,d,v,t)) if f==g and s==u else K.zero
                       for g,u,t in first] for f,s,v in second],(len(second),len(first)),K)
                E=DM([[inverse_residual[a,b,c,d,e,g,i,j,k,l] for g,k,l in end]
                      for e,i,j in start],(len(start),len(end)),K)
                # E = X^-1 - A D^-1 B; the new polynomial is B X A - D.
                expected=B*(E+A*D.inv()*B).inv()*A-D
                self.assertEqual(actual.to_list(),expected.to_list(),(a,b,c,d))
                checked+=actual.shape[0]*actual.shape[1]
                nonzero+=len(actual.to_dok())
            self.assertEqual(checked,len(inverse_residual))
            self.assertGreater(nonzero,0)

    def test_nonsymmetric_nondiagonal_multiplicity_three(self):
        spec=gauge(braided_h27())
        K,N,value=self.data(spec)
        blocks=list(reverse_hexagon_blocks(spec['labels'],N,value,K))
        self.assertTrue(blocks)
        self.assertTrue(all(not block.to_dok() for _,block in blocks))
        self.assertEqual(sum(block.shape[0]*block.shape[1] for _,block in blocks),2835)

    def test_singular_unknown_braiding_is_not_inverted(self):
        spec=field_a4()[1]
        K,N,value=self.data(spec,singular=True)
        blocks=list(reverse_hexagon_blocks(spec['labels'],N,value,K))
        self.assertTrue(blocks)
        self.assertTrue(any(block.to_dok() for _,block in blocks))


class GeneratorPairsTest(unittest.TestCase):
    def test_complete_nonsymmetric_multiplicity_three_from_nine_coordinates(self):
        known=gauge(braided_h27())
        K,N,F,R=exact(known)
        for generator in ('X1','X2'):
            seeds={key:value for key,value in R.items() if key[:2]==(generator,generator)}
            self.assertEqual(len(seeds),9)
            for copy in (1,3):
                actual=reconstruct_from_pairs(known['labels'],known['unit'],N,F,seeds,
                                               [generator],H27_STEPS[generator],K,copy=copy)
                self.assertEqual(actual,R)

    def test_missing_extra_or_invalid_plan_cannot_create_values(self):
        known=field_a4()[1]
        K,N,F,R=exact(known)
        seeds={key:value for key,value in R.items() if key[:2]==('3','3')}
        zero=next(key for key,value in seeds.items() if not value)
        missing=dict(seeds); del missing[zero]
        extra=dict(seeds); extra[next(key for key in R if key[:2]!=('3','3'))]=K.zero
        for bad in (missing,extra):
            with self.assertRaisesRegex(ValueError,'missing or extra'):
                reconstruct_from_pairs(known['labels'],known['unit'],N,F,bad,['3'],A4_STEPS,K)
        for steps in ([],[('3','3','3')],[('1p','1pp','3')]):
            with self.assertRaises(ValueError):
                reconstruct_from_pairs(known['labels'],known['unit'],N,F,seeds,['3'],steps,K)
        for copy in (0,True):
            with self.assertRaises(ValueError):
                reconstruct_from_pairs(known['labels'],known['unit'],N,F,seeds,['3'],A4_STEPS,K,copy=copy)

    def test_fixed_inverse_rejects_unknown_dependent_associators(self):
        from sympy.polys.polyerrors import CoercionFailed
        for base in (QQ,QQ.algebraic_field(I)):
            K=base.poly_ring('x')
            x=K.gens[0]
            A=DM([[K.one,K.convert(2)],[K.zero,K.one]],(2,2),K)
            self.assertEqual((A*fixed_inverse(A)).to_list(),DM.eye(2,K).to_list())
            with self.assertRaises(CoercionFailed):
                fixed_inverse(DM([[x]],(1,1),K))


class FieldSeedSearchTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.known=field_control()
        cls.nf=dict(cls.known,R={})
        cls.result=search(cls.nf,['o1'],[('o2','o1','o1')])

    def check_candidates(self,known,result):
        self.assertEqual(result['status'],'finite_hexagon_candidates')
        self.assertEqual(len(result['candidates']),3)
        good=0
        for candidate in result['candidates']:
            self.assertEqual(candidate['N'],known['N'])
            self.assertEqual(candidate['F'],known['F'])
            self.assertEqual(candidate['coefficient_field'],known['coefficient_field'])
            _,_,_,R=exact(candidate)
            forward,reverse=residuals(candidate,R)
            self.assertEqual(forward,{'equations':27,'nonzero':0})
            good += reverse['nonzero']==0
        self.assertEqual(good,3)
        decode=ALG.LiteralDecoder(known.get('coefficient_field'))
        reference={key:ALG.serialize(decode(value)) for key,value in known['R'].items()}
        self.assertIn(reference,[candidate['R'] for candidate in result['candidates']])

    def test_gauged_field_through_roots_and_complete_reconstruction(self):
        self.check_candidates(self.known,self.result)

    def test_other_generators_preserve_all_two_hexagon_solutions(self):
        expected={json.dumps(c['R'],sort_keys=True) for c in self.result['candidates']}
        for generators,steps in [(['o2'],[('o1','o2','o2')]),(['o1','o2'],[])]:
            with self.subTest(generators=generators):
                result=search(self.nf,generators,steps)
                self.assertEqual({json.dumps(c['R'],sort_keys=True)
                                  for c in result['candidates']},expected)

    def test_conjugate_coefficient_embedding_is_preserved(self):
        known=deepcopy(self.known)
        known['coefficient_field']['root_index']=1
        result=search(dict(known,R={}),['o1'],[('o2','o1','o1')])
        self.check_candidates(known,result)

    def test_unsupported_field_root_solver_is_not_a_rejection(self):
        with patch('seed_search.solve_poly_system',
                   side_effect=NotImplementedError('field root extraction unavailable')):
            with self.assertRaisesRegex(NotImplementedError,'field root extraction unavailable'):
                search(self.nf,['o1'],[('o2','o1','o1')])


class LinearReductionTest(unittest.TestCase):
    def assert_same_ideal(self, equations, original):
        result=eliminate_linear(equations,original)
        before=groebner([p.as_expr() for p in equations],*original.symbols,
                       domain=original.domain)
        if result is None:
            self.assertEqual(list(before),[1])
            return
        reduced,equations,lift,_=result
        constraints=[x-p.as_expr() for x,p in zip(original.symbols,lift)]
        constraints += [p.as_expr() for p in equations]
        self.assertEqual(list(before),list(groebner(constraints,*original.symbols,
                                                   domain=original.domain)))
        return result

    def test_affine_substitution_and_newly_linear_constraints(self):
        R,x,y,z,w=ring('x,y,z,w',QQ)
        reduced,equations,lift,rounds=self.assert_same_ideal(
            [x-y, x*y-y**2+z-1, (z-1)*w, y**2-2],R)
        self.assertEqual(reduced.symbols,(R.symbols[1],R.symbols[3]))
        self.assertEqual([str(p) for p in lift],['y','y','1','w'])
        self.assertEqual([str(p) for p in equations],['y**2 - 2'])
        self.assertEqual(rounds,2)

    def test_fully_linear_inconsistent_and_empty_systems(self):
        R,x,y=ring('x,y',QQ)
        reduced,equations,lift,_=self.assert_same_ideal([x-2,y+3],R)
        self.assertEqual(reduced.ngens,0)
        self.assertEqual(equations,[])
        self.assertEqual([p.as_expr() for p in lift],[2,-3])
        for bad in ([x-1,x-2],[x-1,x**2],[R.one]):
            self.assertIsNone(self.assert_same_ideal(bad,R))
        reduced,equations,lift,rounds=self.assert_same_ideal([],R)
        self.assertEqual((reduced,equations,lift,rounds),(R,[],[x,y],0))

    def test_unknown_factors_are_never_divided_out(self):
        R,x,y,z=ring('x,y,z',QQ)
        reduced,equations,lift,_=self.assert_same_ideal([z-x,x*y],R)
        self.assertEqual([str(p) for p in equations],['y*z'])
        self.assertEqual([str(p) for p in lift],['z','y','z'])
        # Both axes remain: x=z=0 with arbitrary y, and y=0 with arbitrary z.
        self.assertEqual(reduced.ngens,2)

    def test_exact_algebraic_coefficients(self):
        K=QQ.algebraic_field(sqrt(2))
        R,x,y=ring('x,y',K)
        reduced,equations,lift,_=self.assert_same_ideal([x-K.unit*y,y**2-2],R)
        self.assertEqual(lift[0],K.unit*reduced.gens[0])
        self.assertEqual(len(equations),1)

    def test_embedded_coefficients_survive_equation_and_lift_conversion(self):
        for generator in (I,-I,sqrt(2),sqrt(2)+I):
            with self.subTest(generator=generator):
                K=ALG.Field([generator]).K
                R,x,y=ring('x,y',K)
                reduced,equations,lift,_=eliminate_linear([x-K.unit*y,y**2-2],R)
                for polynomial in [*equations,*lift]:
                    expression=polynomial_expression(polynomial)
                    self.assertFalse(expression.atoms(AlgebraicNumber))
                    self.assertEqual(reduced.from_expr(expression),polynomial)
                self.assertEqual(polynomial_expression(lift[0]),generator*reduced.symbols[0])

    def test_sparse_high_variable_elimination(self):
        R,*x=ring(tuple(f'x{i}' for i in range(32)),QQ)
        equations=[x[i]-x[-1] for i in range(31)]+[x[0]*x[1]-2]
        with patch('sympy.polys.densebasic.dmp_from_dict',
                   side_effect=AssertionError('dense many-variable conversion')):
            reduced,equations,lift,_=eliminate_linear(equations,R)
        self.assertEqual(reduced.ngens,1)
        self.assertEqual([str(p) for p in equations],['x31**2 - 2'])
        self.assertEqual(lift,[reduced.gens[0]]*32)


class SeedSearchTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _, cls.known = field_a4()
        cls.nf = {key:deepcopy(value) for key,value in cls.known.items() if key!='R'}
        cls.result = search(cls.nf,['3'],A4_STEPS)

    def test_no_supplied_braiding_and_all_two_hexagon_roots(self):
        self.assertNotIn('R',self.nf)
        self.assertEqual(self.result['status'],'finite_hexagon_candidates')
        self.assertEqual(self.result['seed_variables'],9)
        self.assertEqual(self.result['complete_R_coordinates'],15)
        self.assertEqual(self.result['forward_rows'],178)
        self.assertEqual(self.result['forward_polynomials'],68)
        self.assertEqual(self.result['reverse_rows'],178)
        self.assertEqual(self.result['distinct_polynomials'],140)
        self.assertEqual(len(self.result['candidates']),4)
        for candidate in self.result['candidates']:
            self.assertEqual(candidate['F'],self.nf['F'])
            self.assertEqual(candidate['N'],self.nf['N'])
            _,_,_,R=exact(candidate)
            self.assertEqual(residuals(candidate,R),[
                {'equations':178,'nonzero':0},{'equations':178,'nonzero':0}])
        expected=exact(self.known)[3]
        self.assertTrue(any(exact(candidate)[3]==expected
                            for candidate in self.result['candidates']))

    def test_nondiagonal_basis_preserves_the_entire_solution_set(self):
        transformed=gauge(self.known)
        del transformed['R']
        result=search(transformed,['3'],A4_STEPS,copy=2)
        self.assertEqual(len(result['candidates']),4)
        expected=[exact(gauge(candidate))[3] for candidate in self.result['candidates']]
        actual=[exact(candidate)[3] for candidate in result['candidates']]
        self.assertTrue(all(row in expected for row in actual))
        self.assertTrue(all(row in actual for row in expected))

    def test_supplied_R_or_missing_F_does_not_become_an_answer(self):
        with self.assertRaisesRegex(ValueError,'no supplied R'):
            search(self.known,['3'],A4_STEPS)
        missing=deepcopy(self.nf)
        missing['F']={key:value for key,value in missing['F'].items()
                      if key.split('|')[:3]!=['3','3','3']}
        with self.assertRaises(KeyError):
            search(missing,['3'],A4_STEPS)

    def test_roots_can_extend_the_supplied_coefficient_field(self):
        spec=kit.presentation(['e','s'],'e',[
            ['e','e','e',1],['e','s','s',1],['s','e','s',1],['s','s','e',1]],
            {kit.fkey('s','s','s','s','e','e',1,1,1,1):kit.integer(-1)},
            indexing='multiplicity@v2')
        result=search(spec,['s'],[])
        omitted=dict(spec)
        omitted.pop('R',None)
        self.assertEqual(result['candidates'],search(omitted,['s'],[])['candidates'])
        self.assertEqual(len(result['candidates']),2)
        roots=[ALG.LiteralDecoder()(candidate['R']['s|s|e|1|1'])
               for candidate in result['candidates']]
        self.assertEqual(set(roots),{-I,I})
        for candidate in result['candidates']:
            K,_,_,R=exact(candidate)
            self.assertTrue(all(row['nonzero']==0 for row in residuals(candidate,R)))

    def test_solver_terminal_cases_preserve_nonresults(self):
        # Inject elementary necessary systems to check solver bookkeeping;
        # these mocked equations are not category-verification evidence.
        spec=kit.presentation(['e','s'],'e',[
            ['e','e','e',1],['e','s','s',1],['s','e','s',1],['s','s','e',1]],
            {kit.fkey('s','s','s','s','e','e',1,1,1,1):kit.integer(1)},
            indexing='multiplicity@v2')
        for equations,status in [
            ([], 'positive_dimensional_not_solved'),
            ([[(1,1),(-1,0)]], 'finite_hexagon_candidates'),
            ([[(1,1),(-1,0)],[(1,1),(-2,0)]], 'inconsistent_hexagon_equations'),
            ([[(1,2),(-1,0)],[(1,2),(-2,0)]], 'inconsistent_hexagon_equations'),
        ]:
            with self.subTest(equations=equations), \
                 patch('seed_search.reverse_hexagon_blocks',return_value=[]), \
                 patch('seed_search.hexagon_coordinates',return_value=range(len(equations))), \
                 patch('seed_search.hexagon_terms',side_effect=lambda labels,fusion,i:
                       [(c,[('R',('s','s','e',1,1))]*power) for c,power in equations[i]]):
                result=search(spec,['s'],[])
            self.assertEqual(result['status'],status)
            if status=='finite_hexagon_candidates':
                self.assertEqual(len(result['candidates']),1)
                self.assertEqual(result['reduced_variables'],0)
                self.assertEqual(ALG.LiteralDecoder()(
                    result['candidates'][0]['R']['s|s|e|1|1']),1)
            else:
                self.assertEqual(result['candidates'],[])

    def test_unsupported_root_solver_is_not_an_inconsistent_system(self):
        with patch('seed_search.solve_poly_system',
                   side_effect=NotImplementedError('root extraction unavailable')):
            with self.assertRaisesRegex(NotImplementedError,'root extraction unavailable'):
                search(self.nf,['3'],A4_STEPS)


def cold_check(record,candidate,target):
    """The same actual retained-proof consumer for both known controls."""
    from autotqft.evidence import category_record as RECORD
    from autotqft.realization.category_input import export_category_input

    target.mkdir()
    RECORD.retain(record,target/RECORD.FILE)
    with patch('subprocess.Popen',side_effect=AssertionError('cold read invoked mathematics')):
        exported=export_category_input(target)
    assert exported['presentation_summary']['completeness']=='complete_N_F_R'
    assert exported['complete_presentation']==candidate


def consumer():
    """N/F only -> finite candidates -> full proof with shared NF -> cold read."""
    from autotqft.backends.category_execution import verify_record

    began=time.monotonic()
    _,known=field_a4()
    nf=dict(deepcopy(known),R={})
    result=search(nf,['3'],A4_STEPS,
                  observe=lambda event:print(json.dumps(event),file=sys.stderr,flush=True))
    encoded=lambda spec:json.dumps(spec,ensure_ascii=False,allow_nan=False).encode('utf-8')
    print('checking complete N/F once before the four conditional R proofs',file=sys.stderr,flush=True)
    parent=verify_record(encoded(nf),braided=False,deadline=time.monotonic()+120)
    assert parent.outcome=='PROVED',parent.checks
    checked=[]
    with tempfile.TemporaryDirectory(prefix='generator-r-seed-consumer-') as temporary:
        root=Path(temporary)
        for ordinal,candidate in enumerate(result['candidates']):
            print(f'checking complete R branch {ordinal+1}/{len(result["candidates"])}',
                  file=sys.stderr,flush=True)
            record=verify_record(encoded(candidate),braided=True,fusion_parent=parent,
                                 deadline=time.monotonic()+120)
            assert record.outcome=='PROVED',record.checks
            assert record.scope=='NFR' and record.fusion_parent.input_bytes==parent.input_bytes
            cold_check(record,candidate,root/str(ordinal))
            checked.append(dict(branch=ordinal,checks=record.checks,cold_NFR_equal=True))
        adverse=deepcopy(result['candidates'][0])
        # A one-dimensional output block is still nonzero/invertible, but its
        # value is incompatible with the untouched complete N/F and other R.
        adverse['R']['3|3|1|1|1']={'rat':[2,1]}
        rejected=verify_record(encoded(adverse),braided=True,fusion_parent=parent,
                               deadline=time.monotonic()+120)
        assert rejected.outcome=='DISPROVED',rejected.checks
        assert 'hex' in rejected.checks[-1]['detail'].lower(),rejected.checks
    return dict(scope='Known multiplicity-two seed-search control, no novelty or UMTC claim',
        search={key:value for key,value in result.items() if key!='candidates'},
        parent_checks=parent.checks,branches=checked,adverse_checks=rejected.checks,
        full_F_checks_reused=1,temporary_duplicate_records_removed=True,
        total_seconds=time.monotonic()-began,
        peak_parent_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*(1 if sys.platform=='darwin' else 1024))


def field_consumer():
    """Actual algebraic-field solve, complete proof and retained positive data."""
    from autotqft.backends.category_execution import verify_record

    began=time.monotonic()
    known=field_control()
    nf=dict(known,R={})
    result=search(nf,['o1'],[('o2','o1','o1')],
                  observe=lambda event:print(json.dumps(event),file=sys.stderr,flush=True))
    assert len(result['candidates'])==3,result
    encoded=lambda spec:json.dumps(spec,ensure_ascii=False,allow_nan=False).encode('utf-8')
    parent=verify_record(encoded(nf),braided=False,deadline=time.monotonic()+120)
    assert parent.outcome=='PROVED',parent.checks
    decode=ALG.LiteralDecoder(known['coefficient_field'])
    reference={key:ALG.serialize(decode(value)) for key,value in known['R'].items()}
    checked,retained_reference=[],False
    with tempfile.TemporaryDirectory(prefix='generator-r-field-consumer-') as temporary:
        for ordinal,candidate in enumerate(result['candidates']):
            print(f'checking algebraic-field R branch {ordinal+1}/3',file=sys.stderr,flush=True)
            record=verify_record(encoded(candidate),braided=True,fusion_parent=parent,
                                 deadline=time.monotonic()+120)
            assert record.fusion_parent.input_bytes==parent.input_bytes
            if record.outcome=='PROVED':
                assert record.scope=='NFR'
                cold_check(record,candidate,Path(temporary)/str(ordinal))
                retained_reference |= candidate['R']==reference
            else:
                assert record.outcome=='DISPROVED',record.checks
                assert 'hex' in record.checks[-1]['detail'].lower(),record.checks
            checked.append(dict(branch=ordinal,outcome=record.outcome,checks=record.checks,
                                cold_NFR_equal=record.outcome=='PROVED'))
    assert sum(row['outcome']=='PROVED' for row in checked)==3,checked
    assert retained_reference
    return dict(scope='Known gauged C3: three two-hexagon candidates, three full proofs; no novelty',
        search={key:value for key,value in result.items() if key!='candidates'},
        parent_checks=parent.checks,branches=checked,known_R_retained=retained_reference,
        temporary_duplicate_records_removed=True,total_seconds=time.monotonic()-began,
        peak_parent_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*(1 if sys.platform=='darwin' else 1024))


def scale_probe():
    """One 45-second exploratory control, not a framework execution limit."""
    last={}
    def observe(event):
        last.update(event)
        print(json.dumps(event),file=sys.stderr,flush=True)
    def expired(*args):
        raise TimeoutError('45-second exploratory limit; not a mathematical rejection')
    began=time.monotonic()
    previous=signal.signal(signal.SIGALRM,expired)
    signal.alarm(45)
    try:
        spec=h27()
        del spec['R']
        result=search(spec,['X1'],H27_STEPS['X1'],observe=observe)
        return {key:value for key,value in result.items() if key!='candidates'}
    except TimeoutError as error:
        return dict(status='bounded_incomplete',reason=str(error),last=last,
                    seconds=time.monotonic()-began,
                    peak_parent_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*(1 if sys.platform=='darwin' else 1024))
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM,previous)


if __name__=='__main__':
    if sys.argv[1:]==['--consumer']:
        print(json.dumps(consumer(),indent=2))
    elif sys.argv[1:]==['--field-consumer']:
        print(json.dumps(field_consumer(),indent=2))
    elif sys.argv[1:]==['--scale-probe']:
        print(json.dumps(scale_probe(),indent=2))
    else:
        unittest.main()
