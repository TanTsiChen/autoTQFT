"""Finite reduction controls; known H27 is not a discovery claim."""
from contextlib import redirect_stdout
from io import StringIO
from itertools import product
import unittest

import sympy as S
from sympy.polys.rings import ring
from scalar_reduction import eliminate, scalar_points, search


def value(poly, point, base):
    total = base.zero
    for monomial,coefficient in poly.items():
        for e,v in zip(monomial,point):
            if e:
                coefficient *= v**e
        total += coefficient
    return total


class ReductionTest(unittest.TestCase):
    def reduce(self, polys, domain, units):
        with redirect_stdout(StringIO()):
            return eliminate(polys,domain,units)

    def assert_same_localized_ideal(self, polys, domain, units):
        """Independent small-system oracle, including the nonzero premises.

        Adjoin x_i*u_i=1 and compare ordinary polynomial ideals. This does
        not reuse the method's substitution or monomial-normalization code.
        Keep the oracle on tiny systems; it is not a category solve.
        """
        _,equations,images,_,_ = self.reduce(polys,domain,units)
        inverse = {i:S.Dummy(f'inverse_{i}') for i in sorted(units)}
        nonzero = [domain.symbols[i]*u-1 for i,u in inverse.items()]
        lifted = []
        for coefficient,powers in images:
            expression = domain.domain.to_sympy(coefficient)
            for i,power in enumerate(powers):
                expression *= (domain.symbols[i]**power if power >= 0
                               else inverse[i]**(-power))
            lifted.append(expression)
        constraints = [x-p for x,p in zip(domain.symbols,lifted,strict=True)]
        variables = (*domain.symbols,*inverse.values())
        before = S.groebner([p.as_expr() for p in polys]+nonzero,
                            *variables,domain=domain.domain)
        after = S.groebner([p.as_expr() for p in equations]+constraints+nonzero,
                           *variables,domain=domain.domain)
        self.assertEqual(list(before),list(after))

    def test_localized_ideals_preserve_all_roots_and_free_coordinates(self):
        for base in (S.QQ,S.QQ.algebraic_field(S.sqrt(2))):
            domain,x,y,z = ring('x,y,z',base)
            scale = base(2) if base.is_QQ else base.unit
            cases = [
                ([x*y-scale,y*y-1,z*x-y],{0,1}),
                ([x*x-y,z*x-scale],{0,1}),
                ([x*y-1,x*z],{0,1}),
                ([x*y-z,z*z-1],{0}),
                ([x-y,x*z-y*z+x-2*y],{0,1}),
                ([x-y,x-2*y],{0,1}),
                ([x-1,y-x],{0,1}),
                ([x*x-1],{0}),
                ([],{0,1}),
            ]
            for equations,units in cases:
                with self.subTest(base=base,equations=equations,units=units):
                    self.assert_same_localized_ideal(equations,domain,units)

    def test_inconsistent_scalar_ratio_branch_keeps_other_branches(self):
        domain,x,y = ring('x,y',S.QQ)
        equations = [x*x-y*y,(x-y)*(y*y-1),y*y-4]
        points = scalar_points(equations,domain,{0,1},2,S.QQ(-1))
        self.assertEqual({tuple(p[i] for i in range(2)) for p in points},
                         {(S.QQ(2),S.QQ(2)),(S.QQ(-2),S.QQ(-2))})
        self.assertTrue(all(all(not value(q,[p[0],p[1]],S.QQ) for q in equations)
                            for p in points))

    def test_nonzero_scalar_roots_ignore_zero_and_repeated_root_multiplicity(self):
        domain,x = ring('x',S.QQ)
        self.assertEqual(scalar_points([x*x*(x-1)**2],domain,{0},2,S.QQ(-1)),
                         [{0:S.QQ.one}])

    def compare_points(self, polys, domain, units, choices):
        smaller, equations, images, certificates, free_units = self.reduce(polys,domain,units)
        indices = [domain.symbols.index(s) for s in smaller.symbols]
        accepted = 0
        for values in product(choices,repeat=smaller.ngens):
            if any(not values[indices.index(i)] for i in free_units):
                continue
            point = [domain.domain.one]*domain.ngens
            for i,v in zip(indices,values):
                point[i] = v
            lifted = [value({m:c},point,domain.domain) for c,m in images]
            self.assertTrue(all(lifted[i] for i in units))
            old = all(not value(p,lifted,domain.domain) for p in polys)
            new = all(not value(p,values,domain.domain) for p in equations)
            self.assertEqual(old,new)
            accepted += new
        return accepted, certificates

    def test_nonzero_lift_preserves_two_finite_branches(self):
        domain,x,y,z = ring('x,y,z',S.QQ)
        accepted, certificates = self.compare_points([x*y-2,y*y-1,z*x-y],domain,{0,1},
            [S.QQ(-2),S.QQ(-1),S.QQ.zero,S.QQ(1,2),S.QQ.one,S.QQ(2)])
        self.assertEqual(accepted,2)
        self.assertEqual(len(certificates),1)

    def test_matrix_zero_is_kept(self):
        domain,x,y,z = ring('x,y,z',S.QQ)
        accepted,_ = self.compare_points([x*y-1,x*z],domain,{0,1},
                                        [S.QQ(-1),S.QQ.zero,S.QQ.one])
        self.assertEqual(accepted,2)

    def test_unknown_matrix_entries_are_not_divisors(self):
        domain,x,y,z = ring('x,y,z',S.QQ)
        _,_,_,certificates,_ = self.reduce([x*y-z,z*z-1],domain,{0})
        self.assertFalse(certificates)

    def test_higher_power_does_not_select_one_root(self):
        domain,x = ring('x',S.QQ)
        accepted,certificates = self.compare_points([x*x-1],domain,{0},
                                                   [S.QQ(-1),S.QQ.one])
        self.assertEqual(accepted,2)
        self.assertFalse(certificates)

    def test_positive_pivot_and_exact_algebraic_coefficients(self):
        base = S.QQ.algebraic_field(S.sqrt(2))
        domain,x,y,z = ring('x,y,z',base)
        accepted,certificates = self.compare_points([x*x-y,z*x-base.unit],domain,{0,1},
            [base.one,base.unit,base(2),base.zero])
        self.assertGreater(accepted,0)
        self.assertEqual(certificates[0]['sign'],1)

    def test_contradiction_is_preserved_on_nonzero_domain(self):
        domain,x,y = ring('x,y',S.QQ)
        accepted,_ = self.compare_points([x-y,x-2*y],domain,{0,1},
                                         [S.QQ(-1),S.QQ.zero,S.QQ.one])
        self.assertEqual(accepted,0)

    def test_new_scalar_constraint_from_mixed_equations_is_retained(self):
        domain,x,y,z = ring('x,y,z',S.QQ)
        accepted,_ = self.compare_points([x-y,x*z-y*z+x-2*y],domain,{0,1},
                                         [S.QQ(-1),S.QQ.zero,S.QQ.one])
        self.assertEqual(accepted,0)

    def test_scalar_ratio_branches_are_complete(self):
        base = S.QQ.algebraic_field(S.exp(2*S.pi*S.I/3))
        domain,x,y,z = ring('x,y,z',base)
        equations = [x**3-z**3,y**3-z**3,z**3-1]
        points = scalar_points(equations,domain,{0,1,2},3,base.unit)
        self.assertEqual(len(points),27)
        self.assertEqual(len({tuple(p[i] for i in range(3)) for p in points}),27)
        self.assertTrue(all(all(not value(q,[p[i] for i in range(3)],base)
                                   for q in equations) for p in points))

    def test_missing_ratio_is_not_a_nonexistence_result(self):
        domain,x,y = ring('x,y',S.QQ)
        with self.assertRaisesRegex(NotImplementedError,'ratio relation'):
            scalar_points([x*x-1,y*y-1],domain,{0,1},2,S.QQ(-1))

    def test_nonsplit_roots_and_positive_dimension_stay_unresolved(self):
        domain,x = ring('x',S.QQ)
        with self.assertRaisesRegex(NotImplementedError,'field extension'):
            scalar_points([x*x-2],domain,{0},2,S.QQ(-1))
        with self.assertRaisesRegex(NotImplementedError,'positive-dimensional'):
            scalar_points([],domain,{0},2,S.QQ(-1))

    def test_nonprimitive_phase_is_refused(self):
        domain,x = ring('x',S.QQ)
        with self.assertRaisesRegex(ValueError,'not primitive'):
            scalar_points([x*x-1],domain,{0},2,S.QQ.one)

    def test_all_scalar_variables_may_be_eliminated(self):
        domain,x,y = ring('x,y',S.QQ)
        smaller,equations,images,certificates,units = self.reduce([x-1,y-x],domain,{0,1})
        self.assertEqual(smaller.ngens,0)
        self.assertEqual(equations,[])
        self.assertEqual(images,[(S.QQ.one,(0,0)),(S.QQ.one,(0,0))])
        self.assertEqual(len(certificates),2)
        self.assertFalse(units)

    def test_pointed_search_needs_no_matrix_unknowns(self):
        from autotqft.backends import exact_algebraic as ALG
        from autotqft.verification.category_test import c2
        spec = c2(braided=False)
        spec['indexing'] = 'multiplicity@v2'
        spec['F'] = {key+'|1|1|1|1':v for key,v in spec['F'].items()}
        result = search(spec,['x'],[],order=2,root_of_unity=-1)
        decode = ALG.LiteralDecoder()
        self.assertEqual({decode(c['R']['x|x|1|1|1']) for c in result['candidates']},{-1,1})
        self.assertEqual(result['statistics']['matrix_seed_variables'],0)

    def test_no_ideal_solver_is_required_to_prepare_equations(self):
        from unittest.mock import patch
        from controls import A4_STEPS
        from seed_search import prepare
        from autotqft.verification.category_test import field_a4
        _,known = field_a4()
        with patch('seed_search.groebner',side_effect=AssertionError('unexpected ideal solve')):
            system = prepare(dict(known,R={}),['3'],A4_STEPS)
        self.assertEqual(system['statistics']['seed_variables'],9)
        self.assertTrue(system['polynomials'])
        self.assertEqual(len(system['seed_keys']),system['ring'].ngens)


def consumer(*, changed_basis=False, candidate_search=None):
    """N/F only -> finite seeds -> all complete original records -> cold reads."""
    from copy import deepcopy
    import json
    from pathlib import Path
    import resource
    import sys
    import tempfile
    import time
    from unittest.mock import patch
    from autotqft.backends import exact_algebraic as ALG
    from autotqft.backends.category_execution import verify_record, CategoryVerificationSession
    from controls import h27, braided_h27, gauge, H27_STEPS, exact
    from seed_search_test import cold_check

    began = time.monotonic()
    known = gauge(h27()) if changed_basis else h27()
    nonsymmetric = gauge(braided_h27()) if changed_basis else braided_h27()
    generator,copy = ('X2',3) if changed_basis else ('X1',1)
    nf = dict(known,R={})
    K,_,_,_ = exact(nf)
    print('preparing and solving the selected known-F search',file=sys.stderr,flush=True)
    if candidate_search is not None:
        result = candidate_search(nf,generator,H27_STEPS[generator],copy=copy,
            observe=lambda event:print(json.dumps(event),file=sys.stderr,flush=True))
    else:
        with patch('seed_search.groebner',side_effect=AssertionError('unexpected ideal solve')):
            result = search(nf,[generator],H27_STEPS[generator],copy=copy,
                            order=3,root_of_unity=S.exp(2*S.pi*S.I/3),
                            observe=lambda event:print(json.dumps(event),file=sys.stderr,flush=True))
    search_seconds = time.monotonic()-began
    candidates = result['candidates']
    assert len(candidates)==27
    decoder = ALG.LiteralDecoder(known.get('coefficient_field'))
    coordinates = lambda spec:{k:K.from_sympy(decoder(v)) for k,v in spec['R'].items()}
    returned = [coordinates(c) for c in candidates]
    assert coordinates(known) in returned and coordinates(nonsymmetric) in returned
    assert len({tuple(sorted(row.items())) for row in returned})==27
    encoded = lambda spec:json.dumps(spec,ensure_ascii=False,allow_nan=False).encode()
    complete = []
    def progress(line):
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            return  # Native diagnostic lines are not structured phase events.
        if event.get('state')=='RETURNED' and event.get('phase') in {'MATRIX_PENTAGON','MATRIX_HEXAGON'}:
            assert event['completed']==event['total']
            complete.append({k:event[k] for k in ('phase','completed','total','state')})
            print(json.dumps(complete[-1]),file=sys.stderr,flush=True)
    parent = verify_record(encoded(nf),braided=False,progress=progress,new_session=False)
    assert parent.outcome=='PROVED',parent.checks
    with CategoryVerificationSession(new_session=False) as session:
        records = session.verify_many([encoded(c) for c in candidates],braided=True,
                                      fusion_parent=parent,progress=progress)
    checked = []
    with tempfile.TemporaryDirectory(prefix='scalar-braiding-consumer-') as temporary:
        for ordinal,(candidate,record) in enumerate(zip(candidates,records,strict=True)):
            assert record.outcome=='PROVED' and record.scope=='NFR',record.checks
            assert record.fusion_parent.input_bytes==parent.input_bytes
            cold_check(record,candidate,Path(temporary)/str(ordinal))
            checked.append(dict(branch=ordinal,outcome=record.outcome,checks=record.checks,
                                original_NF_bound=True,cold_complete_equal=True))
        adverse = deepcopy(candidates[0])
        key = next(key for key in adverse['R'] if key.startswith('L01|'))
        adverse['R'][key] = ALG.serialize(2*K.from_sympy(decoder(adverse['R'][key])),field=K)
        negative = verify_record(encoded(adverse),braided=True,fusion_parent=parent,
                                 progress=progress,new_session=False)
        assert negative.outcome=='DISPROVED' and 'hex' in negative.checks[-1]['detail'].lower(),negative.checks
    assert len([e for e in complete if e['phase']=='MATRIX_PENTAGON'])==1
    assert len([e for e in complete if e['phase']=='MATRIX_HEXAGON'])>=27
    return dict(scope='known rank-11, multiplicity-3 complete-F braiding search, no novelty',
        nondiagonal_basis=changed_basis,generator=generator,summand_copy=copy,
        statistics=result['statistics'],search_seconds=search_seconds,branches=checked,
        full_NF_checked_once=True,known_symmetric_and_nonsymmetric_present=True,
        complete_progress=complete,adverse_outcome=negative.outcome,adverse_checks=negative.checks,
        temporary_duplicate_records_removed=True,total_seconds=time.monotonic()-began,
        peak_parent_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*(1 if sys.platform=='darwin' else 1024))


if __name__ == '__main__':
    import json
    import sys
    if sys.argv[1:]==['--consumer']:
        print(json.dumps(consumer(),indent=2))
    elif sys.argv[1:]==['--changed-basis-consumer']:
        print(json.dumps(consumer(changed_basis=True),indent=2))
    else:
        unittest.main()
