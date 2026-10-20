"""Individual round-six ledger, sorted by conservative potential rank gain.

An open row is never closed by the generic modular upper bound. Historical
round-five data are immutable; additional proofs are overlaid by stable keys.
"""
from collections import Counter
from pathlib import Path
import csv
import hashlib
import json
import os

ROOT=Path(__file__).resolve().parents[1]


def e8key(c,p,a,b,i):return f'E8(t={c//8};p={p},a={a},b={b},i={i})'


def main():
    assert Path(os.environ.get('CONDA_PREFIX','')).name=='instrMCPdev'
    old=json.loads((ROOT/'results/neighbours_round5.json').read_text())
    spin=json.loads((ROOT/'results/semispin_round6.json').read_text())
    e8=json.loads((ROOT/'results/round6_e8.json').read_text())
    quantum=json.loads((ROOT/'results/round6_e8_quantum.json').read_text())
    pureb=json.loads((ROOT/'results/round6_pure_b.json').read_text())
    purea=json.loads((ROOT/'results/round6_e8_purea.json').read_text())
    purea8=json.loads((ROOT/'results/round6_e8_purea8.json').read_text())
    d4=json.loads((ROOT/'results/round6_e8_d4.json').read_text())
    higha=json.loads((ROOT/'results/round6_e8_mixed_higha.json').read_text())
    quarter=json.loads((ROOT/'results/quarter_round6.json').read_text())
    refinements={r['class_id']:r for r in quarter['records']}
    quantum_keys={r['class'] for r in quantum['records']}
    pureb_keys={r['class'] for r in pureb['records']}
    purea_keys={r['class_id'] for r in purea['records']}
    purea8_keys={r['class_id'] for r in purea8['records']}
    d4_keys={r.get('class_id',r.get('class')) for r in d4['records']}
    higha_keys={r['class_id'] for r in higha['records']}
    additions={r.get('class_id',r.get('class')):r for r in spin['records']+e8['records']+quantum['records']+pureb['records']+purea['records']+purea8['records']+d4['records']+higha['records']}
    rows=[]
    certificates={
      'M':'K2 modular rank bound r<=c under positive orbifold-module hypotheses; does not prove B905',
      'D0':'K10 all-charge semispin theorem; round-5 residual-center/support-four self-neighbour identification',
      'Q5':'Round-5 quarter-shift full-group calculation; exact only at c=40,56',
      'Q6':'round6_quarter.tex: exact full projective-unitary bound and independently verified rank n/2+2 witness',
      'E5':'Round-5 full enhanced-group proof named in the record',
      'S6':'round6_semispin.tex: split product proof, including cancellations and permutations',
      'C6':'round6_semispin.tex: crossed-glue full connected group and complete component analysis',
      'E6':'round6_e8.tex: full group proof identified in the record',
      'EQ6':'round6_e8_quantum.tex: intrinsic quantum involution and pointwise affine kernel, independently audited branching support',
      'EB6':'round6_pure_b.tex: full pure-B group, central derivatives, compression and all permutation orbits',
      'EA6':'round6_e8_purea.tex: six-A central kernel, OR-pair lemma and all simultaneous permutations',
      'EA8':'round6_e8_purea8.tex: diagonal-center quotient, lifting loss and all simultaneous permutations',
      'ED4':'round6_e8_d4.tex: central intersection, OR support and full coupled triality/component group',
      'EM6':'round6_e8_mixed_higha.tex: strengthened OR bound, mixed inverse-base lemma and every component action',
    }
    for r in old['D_inner_classes']:
        c=r['c'];kind=r['type']
        key=f'D{c}:k{r["support"]}' if kind=='integer support' else f'D{c}:'+('center' if kind=='residual center' else 'quarter')
        exact=r['full_rank_upper'] if r['attained_rank']==r['full_rank_upper'] else None
        closed=r['status']=='excluded'
        row=dict(class_id=key,display_class=key,c=c,base_rank=5*c//8,
                 attained_rank=r['attained_rank'],full_rank_upper=r['full_rank_upper'] if closed else c,
                 full_rank_exact=exact,closed=closed,round5_closed=closed,
                 target=r['target'],certificate_key='Q5' if kind=='quarter-shift class' else 'D0' if closed else 'M',
                 certificate='results/neighbours_round5.json; K13_REPORT.tex round-five semispin classes',
                 remaining_obligation='exact quarter-shift maximum' if closed and exact is None else None)
        rows.append(row)
    for r in old['E8_all_involution_classes']:
        c,p,a,b,i=(r[x] for x in ('c','swaps','A_type_one','B_type_zero','identity_factors'))
        key=e8key(c,p,a,b,i)
        closed=r['status']=='excluded'
        row=dict(class_id=key,display_class=f'E8[{p},{a},{b};{i}]',c=c,base_rank=5*c//8,
                 attained_rank=r['attained_rank'],full_rank_upper=r['full_rank_upper'] if closed else c,
                 full_rank_exact=r['full_rank_exact'],closed=closed,round5_closed=closed,
                 parameters=dict(p=p,a=a,b=b,i=i),target=r['identified_root_or_Lie_algebra'],
                 certificate_key='E5' if closed else 'M',
                 certificate=r['full_group_proof'] if closed else 'K2_REPORT.tex modular bound; round-5 class/character certificate',
                 remaining_obligation=None if closed else 'full central quotient, component action and joint anomaly of the enhanced target')
        rows.append(row)
    assert len(rows)==175 and len({r['class_id'] for r in rows})==175
    assert sum(r['round5_closed'] for r in rows)==33
    for row in rows:
        row['initial_gain_bound']=row['full_rank_upper']-row['base_rank']
        refined=refinements.pop(row['class_id'],None)
        if refined:
            assert row['closed'] and row['full_rank_exact'] is None
            row.update(attained_rank=refined['full_rank_exact'],full_rank_upper=refined['full_rank_exact'],
                       full_rank_exact=refined['full_rank_exact'],remaining_obligation=None,
                       certificate=refined['certificate'],certificate_key='Q6')
        new=additions.pop(row['class_id'],None)
        if new:
            assert not row['closed'],row['class_id']
            assert new['full_rank_exact']==row['base_rank']
            row.update(full_rank_upper=new['full_rank_exact'],full_rank_exact=new['full_rank_exact'],
                       closed=True,remaining_obligation=None,certificate=new['certificate'],
                       certificate_key=(('S6' if new.get('kind')=='split' else 'C6') if row['class_id'].startswith('D')
                                        else 'EQ6' if row['class_id'] in quantum_keys
                                        else 'EB6' if row['class_id'] in pureb_keys
                                        else 'EA6' if row['class_id'] in purea_keys
                                        else 'EA8' if row['class_id'] in purea8_keys
                                        else 'ED4' if row['class_id'] in d4_keys
                                        else 'EM6' if row['class_id'] in higha_keys else 'E6'))
        row['gain_bound']=row['full_rank_upper']-row['base_rank']
        if not row['closed']: row['verdict']='unresolved full group'
        elif row['full_rank_exact'] is None:
            row['verdict']=f'excluded; rank {row["attained_rank"]}--{row["full_rank_upper"]}; exact open'
        else: row['verdict']=f'excluded; exact rank {row["full_rank_exact"]}'
        assert row['attained_rank']<=row['full_rank_upper']
        assert row['closed']==(row['full_rank_upper']<=row['base_rank'])
    assert not additions,additions
    assert not refinements,refinements
    priority=sorted((r for r in rows if not r['round5_closed']),key=lambda r:(-r['initial_gain_bound'],-r['c'],r['class_id']))
    for n,r in enumerate(priority,1):r['round6_review_priority']=n
    rows.sort(key=lambda r:(-r['gain_bound'],-r['c'],r['class_id']))
    closed=sum(r['closed'] for r in rows)
    exact=sum(r['full_rank_exact'] is not None for r in rows)
    sources=['results/neighbours_round5.json','results/semispin_round6.json',
             'results/round6_e8.json','results/round6_e8_quantum.json','results/quarter_round6.json',
             'results/round6_pure_b.json','results/round6_e8_purea.json',
             'results/round6_e8_purea8.json','results/round6_e8_d4.json',
             'results/round6_e8_mixed_higha.json']
    out=dict(status='NOT-KILLED; partial full-group closure',classes_total=175,classes_closed=closed,
             classes_exact=exact,classes_unresolved=175-closed,newly_closed=closed-33,
             previously_closed_intervals_refined=len(quarter['records']),
             unresolved_route_families=4,
             remaining_route_families=['arbitrary BW32/E8 neighbour full anomaly bounds',
                                      'arbitrary Petersen/E8 neighbour full anomaly bounds',
                                      'remaining E8 tensor-power enhanced orbifold full groups',
                                      'BW32 negation quotient images and further enhanced iterations'],
             ordering='descending certified current upper bound on target rank minus base rank; original 142-review order retained separately',
             generic_upper_bound_dependency='K2 modular theorem r<=c, with positive orbifold modules as in the retained regular unitary setting',
             certificate_keys=certificates,records=rows,
             original_142_priority=[r['class_id'] for r in priority],
             counts_by_charge={str(c):dict(Counter('closed' if r['closed'] else 'unresolved' for r in rows if r['c']==c)) for c in (40,48,56,64)},
             source_sha256={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in sources})
    (ROOT/'results/classes_round6.json').write_text(json.dumps(out,indent=2)+'\n')
    with (ROOT/'results/classes_round6.csv').open('w',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['class','c','base rank','gain bound','verdict','certificate'])
        for r in rows:
            writer.writerow([r['class_id'],r['c'],r['base_rank'],f'<= {r["gain_bound"]}',r['verdict'],f'{r["certificate_key"]}: {r["certificate"]}'])
    tex=[r'\begingroup\small',r'\setlength{\tabcolsep}{3pt}',
         r'\begin{longtable}{p{.24\textwidth}rrrp{.24\textwidth}l}',
         r'\toprule Class&$c$&Base rank&Gain bound&Verdict&Certificate\\\midrule\endfirsthead',
         r'\toprule Class&$c$&Base rank&Gain bound&Verdict&Certificate\\\midrule\endhead']
    for r in rows:
        if r['full_rank_exact'] is not None: verdict=f'exact {r["full_rank_exact"]}'
        elif r['closed']:verdict=f'excluded; {r["attained_rank"]}--{r["full_rank_upper"]}'
        else:verdict='unresolved'
        tex.append(f'{r["display_class"]}&{r["c"]}&{r["base_rank"]}&$\\le {r["gain_bound"]}$&{verdict}&{r["certificate_key"]}\\\\')
    tex.extend([r'\bottomrule\end{longtable}',r'\endgroup'])
    (ROOT/'results/classes_round6_table.tex').write_text('\n'.join(tex)+'\n')
    print(f'PASS ledger: closed={closed}/175, exact={exact}, newly closed={closed-33}, unresolved={175-closed}')


if __name__=='__main__':main()
