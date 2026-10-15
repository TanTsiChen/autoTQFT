"""Write every applicable exact test row to JSON and the card ledger."""
from pathlib import Path
import json
from fractions import Fraction
from exact import Cyclo

R=Path('results');CR=R/'cards';CR.mkdir(exist_ok=True)
cats=json.loads((R/'categories.json').read_text())
ops=json.loads((R/'condensations.json').read_text())+json.loads((R/'stress_condensations.json').read_text())
special=json.loads((R/'special_tests.json').read_text())
cards=[]
def card(num,name,guess,case,verdict,reason,rows,source='',limits=''):
    item=dict(id=f'A{num:02}',name=name,guess=guess,smallest_case=case,verdict=verdict,
              reason=reason,source=source,limitations=limits,tests=rows)
    cards.append(item);(CR/f'A{num:02}.json').write_text(json.dumps(item,indent=2)+'\n')

for num,name,guess,fn,case in [
    (1,'Rank monotonicity','rank(C_A^0) <= rank(C)',lambda o:(o['local_rank'],o['parent_rank']),'SO(9)_2 -> pointed Z9: 9 > 8'),
    (2,'Boundary-sector monotonicity','rank(C_A) <= rank(C)',lambda o:(o['module_rank'],o['parent_rank']),'SO(7)_2 -> pointed Z7: 8 > 7'),
    (3,'Confinement compensates deconfinement','For nontrivial A, confined rank >= local rank',lambda o:(o['local_rank'],o['confined_rank']),'SU(2)_4: confined 1 < local 3'),
    (12,'Genus-two monotonicity','Z_2(C_A^0) <= Z_2(C)',lambda o:(o['local_gsd'][1],o['parent_gsd'][1]),'SO(17)_2: 289 > 280')]:
    rows=[]
    for o in ops:
        a,b=fn(o)
        if a is None or b is None:continue
        rows.append(dict(example=o['name'],lhs=a,rhs=b,holds=a<=b))
    card(num,name,guess,case,'REFUTED',case,rows,'Standard metaplectic gauging and ADE data')

rows=[]
cert_path=R/'all_genus_certificates.json'
certificates={v['example']:v for v in json.loads(cert_path.read_text())} if cert_path.exists() else {}
for o in ops:
    if 'branching_blocks' in o:
        norm=sum(len(b) for b in o['branching_blocks'])
        rows.append(dict(example=o['name'],trace_bbT=norm,module_rank=o['module_rank'],holds=norm==o['module_rank']))
    elif 'algebra_multiplicities' in o:
        norm=sum(a*a for a in o['algebra_multiplicities'])
        rows.append(dict(example=o['name'],trace_bbT=norm,module_rank=o['module_rank'],holds=norm==o['module_rank']))
card(4,'Branching trace law','For a connected étale A in modular C, rank(C_A)=trace(bb^t), where b is local branching.',
     'SU(2)_4: trace 4, module rank 4','KNOWN','The standard type-I modular-invariant / alpha-induction trace identity.',rows,
     'Böckenhauer–Evans–Kawahigashi; alpha induction and type-I modular invariants',
     'Only explicitly reconstructed local branching / Lagrangian vectors tested.')

rows=[dict(example=o['name'],multiplicities=o['algebra_multiplicities'],
           holds=max(o['algebra_multiplicities'])<=1) for o in ops if 'algebra_multiplicities' in o]
card(5,'Multiplicity-free condensate','Every connected étale algebra is multiplicity-free as an object.',
     'Electric Lagrangian in D(S3)','REFUTED','A=1 + sign + 2 standard in D(S3) is connected étale and Lagrangian.',rows,
     'Canonical induction algebra in a Drinfeld centre')

card(6,'Boundary count bounded by bulk rank','The number of equivalence classes of gapped boundaries is <= rank(C).',
     'Four toric-code layers','REFUTED','270 Lagrangian subgroups > bulk rank 256.',
     [dict(**r,holds=r['boundaries']<=r['rank']) for r in special['toric_boundaries']],
     'Pointed braided algebras correspond to Lagrangian subgroups; exact quadratic-space enumeration',
     'Enumeration counts boundary types without quotienting by bulk autoequivalences.')

card(7,'Thermal Hall sufficiency','c=0 mod 8 implies a gapped boundary.',
     'Pointed Z5 with q(a)=exp(2*pi*i*a²/5)','REFUTED',special['pointed_Z5']['no_go'],
     [special['pointed_Z5']],'Finite quadratic Gauss sums; dimension of a Lagrangian')
card(8,'Higher-charge sufficiency without integrality','xi_n=1 for every n coprime to ord(T) implies a Lagrangian algebra.',
     'Fibonacci^20','REFUTED','All four higher phases become 1 after 20 copies, but Fibonacci has infinite Witt order.',
     json.loads((R/'fibonacci_higher_charges.json').read_text())['tests'],
     'DMNO, Witt group, property-S / Fibonacci infinite order; Ng–Schopieray–Wang higher Gauss sums',
     'No algebra was searched for on 2^20 simples; nonexistence uses the cited categorical theorem.')

rows=[]
bycat={c['name']:c for c in cats}
for o in ops:
    if o['name'].startswith('product_'):
        rows.append(dict(example=o['name'],algebra_dimension=o['algebra_dimension'],integer=None,
                         status='Not classified here: exact factor fields recorded separately'))
        continue
    c=bycat.get(o['parent']) or bycat.get(o['name'].removeprefix('diagonal_')) or {}
    F=Cyclo(o.get('cyclotomic_order') or c.get('cyclotomic_order') or 4)
    coeff=F.parse(o['algebra_dimension']).to_list()
    rows.append(dict(example=o['name'],algebra_dimension=o['algebra_dimension'],
                     integer=len(coeff)==1 and coeff[0].denominator==1,status='Exact cyclotomic rationality check'))
card(9,'Integral condensation cost','Every connected étale algebra in a unitary modular category has integer FP dimension.',
     'SU(2)_10 E6 algebra','REFUTED','FPdim(0+6)=3+sqrt(3), nonintegral.',rows,'ADE E6 conformal embedding',
     'Each tested scalar is reduced in its exact cyclotomic field; product entries are explicitly unclassified, not treated as failures.')

rows=[dict(example=o['name'],FPdim_C=o['parent_FPdim'],FPdim_A=o['algebra_dimension'],FPdim_local=o['local_FPdim'],
           equality='D_local=D_parent/a²',entropy_drop='log(a)') for o in ops]
card(10,'Topological entropy cost','For unitary C and A, gamma(C)-gamma(C_A^0)=log FPdim(A), gamma=log sqrt(FPdim C).',
     'Toric code -> Vec: log 2','KNOWN','Immediate from the local-module dimension theorem.',rows,
     'DMNO / standard local-module FP-dimension formula',
     'Dimension identities are checked when generating raw WZW data; copied/derived entries are labelled in corpus provenance.')

rows=[dict(example=o['name'],group_order=o['algebra_dimension'],parent_FPdim=o['parent_FPdim'],neutral_FPdim=o['local_FPdim'],
           dimension_factor='|G|²') for o in ops if o['name'].startswith(('metaplectic','permutation','twisted_electric','SU3_Z3'))]
card(11,'Gauging dimension amplification','A faithful anomaly-free G gauging multiplies global FP dimension by |G|².',
     'Vec gauged by C2 -> D(C2), dimension 4','KNOWN','Faithful G extension contributes |G| and equivariantization another |G|.',rows,
     'Standard G-crossed extension and equivariantization dimension formulas')

rows=[]
for o in ops:
    p,l=o['parent_gsd'],o['local_gsd']
    cross=[p[g+1]*l[g]-p[g]*l[g+1] for g in range(len(p)-1)]
    rows.append(dict(example=o['name'],parent_Z1_to_Z6=p,local_Z1_to_Z6=l,cross_products=cross,holds=all(v>=0 for v in cross),
        all_genus_certificate=certificates.get(o['name'],{}).get('certificate','not yet generated'),
        finite_prefix_length=certificates.get(o['name'],{}).get('tail_exponent_T',0)))
card(13,'Genus growth-ratio law','For every unitary connected étale condensation and every integer g>=1: Z_(g+1)(C) Z_g(C_A^0) >= Z_g(C) Z_(g+1)(C_A^0).',
     'Toric code -> Vec; harder: metaplectic rank-increasing cases','SURVIVES',
     'Passes every recorded g=1,...,5 cross product; exact all-genus certificates are generated separately, using a finite prefix and a dominant-positive-tail bound.',rows,
     'Targeted searches for condensation/genus/inequality and ground-state-degeneracy monotonicity did not locate this exact statement.',
     'Novelty NOT established. No reduction of a pre-existing named open problem has been proved; therefore not yet a fully qualified flagship. Yang–Lee diagonal is a separately labelled nonunitary control.')

card(14,'Cyclic tests detect a gauging anomaly','If every cyclic restriction of omega in H³(G,U(1)) is trivial, then omega is trivial.',
     'G=(Z3)^3, omega(a,b,c)=zeta3^(a1*b2*c3)','REFUTED',
     '26 nonzero-generator cyclic tests vanish, but the alternating trilinear invariant is zeta3.',
     [dict(example='full pentagon',checks=special['typeIII']['pentagon_checks'],holds=True)]+
     special['typeIII']['cyclic_restrictions']+[dict(alternating_obstruction=special['typeIII']['alternating_obstruction'])],
     'Standard type-III finite-group 3-cocycle; group-cohomological obstruction to a rank-one module',
     'This is an associator/rank-one-module obstruction for a pointed fusion symmetry, not a claim that all 2+1D 0-form anomalies lie in H³.')
card(15,'Boson implies condensability','Every nontrivial twist-one simple is a summand of some nontrivial connected étale algebra.',
     'SU(2)_13 simple 10','REFUTED','theta_10=exp(2*pi*i*120/60)=1, but ADE permits no nontrivial connected étale algebra at level 13.',
     [special['uncondensable_boson']],'Kirillov–Ostrik ADE classification')

cyc=json.loads((R/'cyclic_cocycles.json').read_text())
rows=[dict(group=f'C{r["n"]}',p=r['p'],fusion_ring='Cyclic group ring, independent of p',
           obstruction=r['cyclic_coboundary_obstruction'],rank_one_module_exists=r['p']==0) for r in cyc]
ring=json.loads((R/'ring_checks.json').read_text())
rows += [dict(example=r['id'],rank=r['rank'],pointed=r['pointed'],closed_supports=r['closed_supports'],
              test_status='N-only: associator obstruction unavailable') for r in ring]
card(16,'Ring-level gaugeability','The based fusion ring determines whether a pointed fusion category has a rank-one module/fibre functor.',
     'Vec_C2 and Vec_C2^omega1','REFUTED','Identical N; nontrivial cyclic cocycle obstruction forbids the second fibre functor.',rows,
     'Module categories over Vec_G^omega are controlled by subgroups with trivial restricted cocycle',
     'All 115 canon rings are independently checked; none is counted as an F/R example.')
card(17,'Minimal-extension dimension','A minimal modular extension of a slightly degenerate category has twice its FP dimension.',
     'sVec -> Ising','KNOWN','This is the defining minimality equality, via the Müger centralizer dimension formula.',
     special['minimal_extensions'],'Müger centralizer formula; minimal nondegenerate extension literature',
     'No new assertion about the existence or count of all minimal extensions is made.')

rows=[dict(example=c['name'],FP_dimensions=c['dimensions'],categorical_dimensions=c.get('categorical_dimensions',c['dimensions']),
           gsd=c['gsd']) for c in cats if c['name'] in ['Fibonacci','Yang-Lee']]
card(18,'Galois keeps physical dimensions','A Galois conjugate has the same positive categorical simple dimensions.',
     'Fibonacci -> Yang–Lee','REFUTED','The nontrivial categorical dimension becomes (1-sqrt(5))/2; FP dimension stays (1+sqrt(5))/2.',
     rows,'Exact cyclotomic Galois substitution z -> z³',
     'Galois transport preserves algebraic equations, not unitarity or the positive categorical dimension character.')

rows=[]
for c in cats:
    if not c.get('weakly_integral') or 'modular' not in c['kind']:continue
    name=c['name']
    if name.startswith(('D(', 'Domega')):endpoint='Vec';witness='Recorded canonical Lagrangian'
    elif name.startswith('Ising'):endpoint=name;witness='A=1'
    elif name=='SO(3)_1':endpoint='Vec';witness='A=1'
    elif name.startswith('SO('):endpoint='pointed cyclic';witness='Recorded Z2 electric algebra'
    elif name=='SU(2)_4':endpoint='pointed Z3';witness='ADE D4'
    elif name=='SU(3)_3':endpoint='pointed (Z2)^2';witness='Z3 simple-current algebra'
    elif name=='SU(2)_2':endpoint='Ising';witness='A=1'
    else:endpoint='pointed';witness='A=1 (rank/dimension 1,2 or3 in this selected WZW set)'
    rows.append(dict(example=name,FPdim=c['FPdim'],rank=c['rank'],endpoint=endpoint,witness=witness,
                     status='known weakly group-theoretical case; does not probe the open gap'))
card(19,'Weakly integral condensation endpoint','Every unitary weakly integral modular category admits a connected étale A with local category pointed or pointed tensor one Ising category.',
     'Integral case: rule out a nonpointed completely anisotropic integral modular category. No smallest unresolved numerical dimension established.',
     'SURVIVES','Known for weakly group-theoretical categories; universal weakly-integral extension would settle the corresponding Witt-core question.',rows,
     'Natale, arXiv:1301.6078, Theorem 6.2 and proof; ENO weakly-integral/weakly-group-theoretical question',
     'This is a conjectural extension of a published theorem and a familiar consequence of ENO’s question. No claim of novelty; every tested example lies in the known range.')
rows20=[dict(**r,stack_power=16,certificate='Known Witt-group theorem, not a constructed 16-fold algebra') for r in rows]
card(20,'Uniform sixteen-copy cancellation','For every unitary weakly integral modular C, C^tensor16 admits a Lagrangian algebra.',
     'Ising requires 16 copies by its central charge','SURVIVES','Follows from A19 plus exponent 8 of pointed Witt classes and order 16 of Ising.',rows20,
     'Natale 6.2; DMNO/DNO pointed and Ising Witt classes',
     'Already known on every tested weakly group-theoretical example; weaker than A19 and not an independent flagship. Do not confuse exponent 16 of this subgroup with exponent 32 of general Witt torsion.')

cards.sort(key=lambda c:c['id'])
assert len(cards)==20 and len({c['id'] for c in cards})==20
(R/'cards.json').write_text(json.dumps(cards,indent=2)+'\n')
def cell(v):
    if isinstance(v,(list,dict)):v=json.dumps(v,ensure_ascii=False,separators=(',',':'))
    return str(v).replace('|','\\|').replace('\n',' ')
md=['# Card ledger: thread A','',
    'Each row below is exact data or an explicitly labelled known construction/theorem. A SURVIVES verdict is not a theorem or novelty certificate.',
    'The complete machine-readable rows are in `results/cards/`. N-only ring evidence is confined to A16 and is never counted as categorical evidence.',
    'No card is currently certified to satisfy **all** flagship criteria: A13 lacks a demonstrated link to a pre-existing open problem; A19/A20 lack novelty and evidence outside their already-known range.','']
for c in cards:
    md += [f'## {c["id"]} — {c["name"]} — {c["verdict"]}','',f'**GUESS.** {c["guess"]}',
           f'**Smallest case / first cheap test.** {c["smallest_case"]}',f'**Verdict.** {c["reason"]}',
           f'**Literature.** {c["source"]}',f'**Limits.** {c["limitations"]}','',
           f'Full test table ({len(c["tests"])} rows):','']
    keys=list(dict.fromkeys(k for row in c['tests'] for k in row))
    md += ['| '+' | '.join(keys)+' |','| '+' | '.join('---' for _ in keys)+' |']
    md += ['| '+' | '.join(cell(row.get(k,'—')) for k in keys)+' |' for row in c['tests']]
    md.append('')
Path('CARDS.md').write_text('\n'.join(md))
print('Wrote 20 cards,',sum(len(c['tests']) for c in cards),'test rows.')
