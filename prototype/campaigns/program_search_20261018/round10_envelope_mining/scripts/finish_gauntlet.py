"""Exact products, recorded condensation children, and coverage accounting.

Consumes the existing corpus. No category rebuilds. Invoke after the GAP
resume run and mine.py, in instrMCPdev.
"""
import collections, datetime, hashlib, itertools, json, math, pathlib, sys
from fractions import Fraction as F
from mine import load, values

ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.set_int_max_str_digits(30000)

def b1001(r):
    if r['rank']==r['invertibles']:
        return 'OUT_OF_SCOPE_POINTED'
    b2=int(r['dmax'])**2; g=r['invertibles']; a=3*g*b2-r['rank']
    return 'PASS' if a>0 and a*a>=5*g*g*b2*b2 else 'FAIL'

def b1006(r):
    return 'PASS' if r['fs_exponent']<=4*r['invertible_exponent']*int(r['dmax'])**2 else 'FAIL'

def products(rows):
    signatures={}; missing=[]
    for r in rows:
        if not r.get('modular',r['family']=='Double'):
            continue
        K,b2,D=values(r)
        weak=D.degree()==0 and D[0].denominator==1 if K else D.is_Integer is True
        if not weak:
            continue
        if not r.get('fs_exponent') or not r.get('invertible_exponent'):
            missing.append(r['id']);continue
        if K:
            assert b2.degree()==0 and b2[0].denominator==1
            b2=int(b2[0])
        else:
            assert b2.is_Integer
            b2=int(b2)
        key=(r['fs_exponent'],r['invertible_exponent'],b2)
        signatures.setdefault(key,[]).append(r['id'])
    keys=sorted(signatures); pair_count=0; failures=[]; top=[]
    for a,b in itertools.combinations_with_replacement(keys,2):
        N=math.lcm(a[0],b[0]);e=math.lcm(a[1],b[1]);b2=a[2]*b[2]
        q=F(N,4*e*b2);pair_count+=1
        w=dict(factors=[signatures[a][0],signatures[b][0]],N=N,e=e,b2=b2,ratio=str(q))
        if q>1: failures.append(w)
        if len(top)<15 or q>=top[-1][0]:
            top.append((q,w));top=sorted(top,key=lambda t:t[0],reverse=True)[:15]
    # This sufficient criterion certifies ALL finite mixed products from
    # this corpus, including arbitrary support sizes and multiplicities.
    # For the factor j with maximal v2(Nj), lcm(Ni)/lcm(ei) is at most
    # (Nj/ej) * product_{i!=j} oddpart(Ni/ei), by a primewise valuation check.
    closure=[]
    for N,e,b2 in keys:
        if N%e:
            closure.append(dict(N=N,e=e,b2=b2,passes=False,reason='e does not divide N'));continue
        q=N//e;odd=q
        while odd%2==0:odd//=2
        closure.append(dict(N=N,e=e,b2=b2,oddpart_N_over_e=odd,
                            passes=(q<=4*b2 and odd<=b2),example=signatures[N,e,b2][0]))
    return dict(unique_signatures=len(keys),represented_categories=sum(map(len,signatures.values())),
                unordered_pairs_with_repetition=pair_count,pair_failures=failures,largest_pair_ratios=[w for q,w in top],
                all_mixed_product_closure=all(x['passes'] for x in closure),closure_checks=closure,
                missing_invariants=missing,
                B1001='q=r/(g*b^2) is multiplicative; pointed q=1 and passing nonpointed q<=3-sqrt(5)<1, so arbitrary products of passing factors pass.',
                high_power='N and e are unchanged under positive powers; b^2 is raised to that power. The closure criterion covers every power, not just a finite cutoff.')

def condensations(rows):
    by={r['id']:r for r in rows}; checks=[];wall_count=0;magnetic_count=0
    walls=[json.loads(x) for x in (ROOT/'results/walls.jsonl').read_text().splitlines()]
    special=ROOT/'results/c15_wall.json'
    if special.exists():walls.append(json.loads(special.read_text()))
    for wall in walls:
        parent=by['Double_'+wall['parent']]
        dims=wall['dimension_histogram']; assert sum(n for d,n in dims)==wall['rank']
        assert sum(n*d*d for d,n in dims)==wall['global_dimension']
        assert wall['global_dimension']*wall['cost']==parent['global_dimension']
        child_id=wall.get('subgroup_record') or 'Double_Small_'+'_'.join(map(str,wall['subgroup_id']))
        child=by[child_id]
        assert child['global_dimension']*wall['cost']**2==parent['global_dimension']
        assert max(d for d,n in dims)<=parent['dmax'] and child['dmax']<=parent['dmax']
        checks.append(dict(kind='Fun(G/H)',parent=parent['id'],child=child_id,cost=wall['cost'],
                           wall_rank=wall['rank'],wall_dmax=max(d for d,n in dims),wall_global_dimension=wall['global_dimension'],
                           B1001=b1001(child),B1006=b1006(child)))
        wall_count+=1
    for x in map(json.loads,(ROOT/'results/condensations.jsonl').read_text().splitlines()):
        parent=by['Double_'+x['parent']]; child_id='Double_Small_'+'_'.join(map(str,x['quotient_id'])); child=by[child_id]
        assert child['global_dimension']*x['cost']**2==parent['global_dimension']
        assert child['dmax']<=parent['dmax']
        checks.append(dict(kind='C[N]',parent=parent['id'],child=child_id,cost=x['cost'],
                           B1001=b1001(child),B1006=b1006(child)))
        magnetic_count+=1
    assert all(x[c]!='FAIL' for x in checks for c in ['B1001','B1006'])
    return dict(electric_walls=wall_count,magnetic_local_children=magnetic_count,
                distinct_local_children=len({x['child'] for x in checks}),checks=checks,
                scope='Cards B1001/B1006 are modular: evaluated on local children only. Full electric walls have independent dimension/max-dimension checks; their modularity is not assumed.')

def coverage(rows):
    fields=['rank','global_dimension','invertibles','invertible_exponent','dmax','fs_exponent','twist_order','linear_T_conductor',
            'galois_orbits','central_charge_mod8','higher_central_charges','higher_central_charges_coprime',
            'boundary_count','fusion_subcategory_count','adjoint_dimension','universal_grading_order',
            'max_fusion_multiplicity','z_genus','lens_spaces','lens_p_1']
    groups=collections.defaultdict(list)
    for row in rows:groups[row['family']].append(row)
    sources={f:str(v[0].get('realization','')) for f,v in groups.items()}
    counts={f:dict(records=len(v),known={k:sum(x.get(k) is not None for x in v) for k in fields}) for f,v in groups.items()}
    small=[r for r in rows if r['family']=='Double' and r['group_id'].startswith('Small_')]
    by_order=collections.Counter(r['group_order'] for r in small)
    expected=json.loads((ROOT/'results/smallgroups_expected.json').read_text())
    assert [by_order[i] for i in range(1,101)]==expected
    hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((ROOT/'results').glob('*.jsonl')) if 'incomplete' not in p.name}
    hashes['results/exotic_center.json']=hashlib.sha256((ROOT/'results/exotic_center.json').read_bytes()).hexdigest()
    return dict(recorded_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),total_records=len(rows),
                counts_by_family=counts,provenance_by_family=sources,file_hashes=hashes,
                small_groups_by_order=dict(sorted(collections.Counter(r['group_order'] for r in small).items())),
                smallgroups_completeness=dict(expected_file='results/smallgroups_expected.json',all_100_orders_match=True,total=sum(expected)),
                small_groups_through_60=sum(r['group_order']<=60 for r in small),
                conventions=['Records are presentations, not counts of inequivalent categories.',
                  'WZW means simply connected integrable affine construction; B/D are Spin type, not all SO global forms.',
                  'linear_T_conductor is the order of the specified linear normalization, not a canonical minimum over normalizations.',
                  'Galois orbits for Rep(G) use ordinary character fields; these are excluded from modular pooled frontiers.',
                  'Formula-valued higher central charges and lens invariants are distinguished from evaluated scalars.',
                  'Missing invariants are null, never zero; categorical existence is supplied by the stated construction/source.'],
                gaps=['Nonabelian twisted doubles are not exhaustively enumerated.',
                  'Most nonabelian-double Galois orbits, fusion lattices, boundary counts and maximum fusion multiplicities are unknown.',
                  'General connected etale algebras in non-group categories are not enumerated.',
                  'The corpus contains selected realized near-group/exotic categories, not a classification of all Morita partners.',
                  'F/R-symbols are not reconstructed; bare ring data are never counted as category realizations.'])

def main():
    rows=load()
    for name,data in [('product_gauntlet',products(rows)),('condensation_gauntlet',condensations(rows)),('coverage_manifest',coverage(rows))]:
        (ROOT/'results'/f'{name}.json').write_text(json.dumps(data,indent=2)+'\n')
        print(name,{k:v for k,v in data.items() if k in ['unique_signatures','represented_categories','unordered_pairs_with_repetition','all_mixed_product_closure','electric_walls','magnetic_local_children','distinct_local_children','total_records','small_groups_through_60']})

if __name__=='__main__':main()
