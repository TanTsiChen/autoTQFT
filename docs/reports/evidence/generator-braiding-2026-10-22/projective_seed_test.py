"""Matrix-seed research controls; complete acceptance stays with native callers."""
from copy import deepcopy
import unittest

from sympy import QQ, sqrt
from sympy.polys.rings import ring

from controls import H27_STEPS, exact, gauge, h27
from projective_seed import projective_points, search, spectator_constraints


class ProjectiveTest(unittest.TestCase):
    def test_disjoint_charts_keep_first_coordinate_zero(self):
        R,x,y = ring('x,y',QQ)
        points,charts = projective_points([x*y],R)
        self.assertEqual({tuple(p) for p in points},{(1,0),(0,1)})
        self.assertEqual([r['points'] for r in charts],[1,1])

    def test_algebraic_roots_keep_both_directions(self):
        for base in (QQ,QQ.algebraic_field(sqrt(2))):
            R,x,y = ring('x,y',base)
            points,_ = projective_points([y*y-2*x*x],R)
            self.assertEqual({tuple(p) for p in points},{(1,sqrt(2)),(1,-sqrt(2))})

    def test_nilpotents_and_empty_projective_set(self):
        R,x,y = ring('x,y',QQ)
        points,_ = projective_points([x*x],R)
        self.assertEqual(points,[[0,1]])
        self.assertEqual(projective_points([x*x,y*y],R)[0],[])

    def test_unbounded_chart_is_not_an_empty_solution(self):
        R,x,y,z = ring('x,y,z',QQ)
        with self.assertRaisesRegex(NotImplementedError,'not finite'):
            projective_points([x*y],R)
        # The first chart is a finite point, but the later chart is a line.
        # Previously found points cannot justify returning a partial answer.
        with self.assertRaisesRegex(NotImplementedError,'not finite'):
            projective_points([x*y,x*z],R)

    def test_nonhomogeneous_equations_cannot_be_projectivized(self):
        R,x,y = ring('x,y',QQ)
        with self.assertRaisesRegex(ValueError,'homogeneous'):
            projective_points([x-y-1],R)

    def test_actual_multiplicity_three_directions_and_independent_scalar_scaling(self):
        from sympy import symbols
        known = h27()
        for changed,generator in ((False,'X1'),(True,'X2')):
            spec = gauge(known) if changed else known
            K,N,F,R = exact(spec)
            keys = [key for key in R if key[:2]==(generator,generator)]
            domain = K.poly_ring(*symbols('r:'+str(len(keys))))
            equations,count = spectator_constraints(spec['labels'],N,
                {key:domain.convert(v,K) for key,v in F.items()},keys,generator,spec['unit'],domain)
            self.assertEqual(count,81)
            points,_ = projective_points(equations,domain.ring)
            self.assertEqual(len(points),9)
            actual = [R[key] for key in keys]
            pivot = next(v for v in actual if v)
            self.assertIn([v/pivot for v in actual],[[K.from_sympy(v) for v in p] for p in points])
            # The homogeneous local tests cannot fix the common scale.
            for scale in (K.one,K(2)):
                values = [v*scale for v in actual]
                for p in equations:
                    total = K.zero
                    for powers,c in p.items():
                        for exponent,v in zip(powers,values,strict=True):
                            c *= v**exponent
                        total += c
                    self.assertFalse(total)

    def test_supplied_answers_and_missing_fixed_data_refused(self):
        known = h27()
        with self.assertRaisesRegex(ValueError,'R answers'):
            search(known,'X1',H27_STEPS['X1'])
        with self.assertRaisesRegex(ValueError,'nonunit'):
            search(dict(known,R={}),known['unit'],H27_STEPS['X1'])
        missing = dict(deepcopy(known),R={})
        key = next(key for key in missing['F'] if key.startswith('X1|X1|X1|'))
        del missing['F'][key]
        with self.assertRaises(KeyError):
            search(missing,'X1',H27_STEPS['X1'])

    def test_pointed_scale_order_is_derived_not_supplied(self):
        from autotqft.backends import exact_algebraic as ALG
        from autotqft.verification.category_test import c2
        nf = c2(braided=False)
        nf['indexing'] = 'multiplicity@v2'
        nf['F'] = {key+'|1|1|1|1':value for key,value in nf['F'].items()}
        result = search(nf,'x',[])
        decode = ALG.LiteralDecoder()
        self.assertEqual({decode(c['R']['x|x|1|1|1']) for c in result['candidates']},{-1,1})
        self.assertEqual(result['statistics']['projective_directions'],1)


def consumer(changed_basis=False):
    """Reuse the complete existing acceptance consumer, compare both searches."""
    import time
    from sympy import exp, pi, I
    from autotqft.backends import exact_algebraic as ALG
    from scalar_reduction import search as scalar_search
    from scalar_reduction_test import consumer as receive

    comparison = {}
    def compared_search(nf,generator,steps,*,copy,observe):
        began = time.monotonic()
        actual = search(nf,generator,steps,copy=copy,observe=observe)
        comparison['matrix_search_seconds'] = time.monotonic()-began
        began = time.monotonic()
        expected = scalar_search(nf,[generator],steps,copy=copy,
            order=3,root_of_unity=exp(2*pi*I/3),observe=observe)
        comparison['scalar_search_seconds'] = time.monotonic()-began
        field,_,_,_ = exact(nf)
        decode = ALG.LiteralDecoder(nf.get('coefficient_field'))
        def values(result):
            return {tuple(sorted((key,field.from_sympy(decode(value))) for key,value in c['R'].items()))
                    for c in result['candidates']}
        assert values(actual)==values(expected)
        comparison.update(complete_sets_equal=True,candidates=len(actual['candidates']),
                          no_supplied_scalar_order_in_matrix_search=True)
        return actual

    result = receive(changed_basis=changed_basis,candidate_search=compared_search)
    result['comparison'] = comparison
    return result


if __name__=='__main__':
    import json
    from pathlib import Path
    import sys
    if len(sys.argv)==3 and sys.argv[1] in ('--consumer','--changed-basis-consumer'):
        result = consumer(changed_basis=sys.argv[1]=='--changed-basis-consumer')
        with Path(sys.argv[2]).open('x',encoding='utf-8') as output:
            json.dump(result,output,indent=2)
            output.write('\n')
    else:
        unittest.main()
