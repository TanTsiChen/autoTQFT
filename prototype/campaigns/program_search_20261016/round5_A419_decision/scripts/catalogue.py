"""Render provenance-aware tables. Never upgrade unretrieved table data."""
from pathlib import Path
import csv
import hashlib
import json
import math
import shutil
from common import ROOT,OUT,C,group_row,save


def read(name):return json.loads((OUT/name).read_text())
def esc(s):return str(s).replace('\\','/').replace('_',r'\_').replace('&',r'\&').replace('#',r'\#').replace('%',r'\%').replace('^',r'\textasciicircum{}')
def table(name,header,rows,spec):
    text='\\begin{longtable}{'+spec+'}\n\\toprule\n'+' & '.join(header)+r' \\'+'\n\\midrule\\endhead\n'
    text+='\n'.join(' & '.join(map(str,row))+r' \\' for row in rows)
    text+='\n\\bottomrule\n\\end{longtable}\n'
    (OUT/name).write_text(text)


def gather_groups():
    data=[]
    for file in ['permutation_groups.json','additional_groups.json','lie_linear.json','lie_unitary.json']:
        data.extend(read(file))
    data.append(read('suzuki8.json'))
    data.extend(read('affine_semilinear.json')['rows'])
    data.extend(read('formula_groups.json')['rows'])
    for r in read('gauntlet_groups.json')['groups']:
        data.append(group_row(r['name'],r['order'],r['classes'],'EXACT_GAUNTLET_BURNSIDE'))
    for r in read('m22_modules.json')['rows']:
        for o in r['orbits_on_dual']:
            data.append(group_row(f"M22 stabilizer (orbit {o['orbit']})",o['stabilizer_order'],o['stabilizer_classes'],'EXACT_SCHREIER_STABILIZER'))
    # Deduplicate only identical labels/order/class data, retaining full source files.
    data=list({(r['name'],r['order'],r['classes']):r for r in data}.values())
    assert all(r['candidate_pass'] for r in data)
    save('group_catalogue.json',dict(rows=data,maximum=max((r for r in data if r['classes']>1),key=lambda r:r['log_ratio'])))
    selected=['M11','M12','M22','M22:2','2^10:M22 (dual-shortened-Golay)',
              '2^10:M22 (shortened-Golay)','PSL(3,4)','Sz(8)','PSU(3,5)','M22 stabilizer (orbit 616)']
    rr=[]
    for name in selected:
        r=next(r for r in data if r['name']==name)
        rr.append([esc(name),r['order'],r['classes'],f"{r['log_ratio']:.9f}"])
    table('group_highlights.tex',['Group','Order','$k$','$a(G)$'],rr,'lrrr')
    maxima=[]
    for k in range(1,15):
        r=max((r for r in data if r['classes']==k),key=lambda r:r['order'])
        maxima.append(dict(k=k,order=r['order'],example=r['name'],status='MAXIMUM_FROM_CLASSIFICATION' if k<=6 else 'ATTAINED_LOWER_BOUND_ONLY'))
    save('landau_attained.json',maxima)
    table('landau_attained.tex',['$k$','Attained order','Example','Status'],
          [[r['k'],r['order'],esc(r['example']),'maximum' if r['k']<=6 else 'lower bound only'] for r in maxima],'rrll')
    with (OUT/'groups.csv').open('w') as f:
        w=csv.writer(f);w.writerow(['group','order','classes','log_ratio','evidence'])
        w.writerows([r['name'],r['order'],r['classes'],r['log_ratio'],r['evidence']] for r in data)
    return data


def sporadics(computed):
    # These are standard reference values recalled for the checklist. Except
    # for M11/M12/M22 they were NOT checked against an accessible ATLAS table.
    raw=[('M11',7920,10,1),('M12',95040,15,2),('M22',443520,12,2),
         ('M23',10200960,17,1),('M24',244823040,26,1),('J1',175560,15,1),
         ('J2',604800,21,2),('J3',50232960,21,2),('J4',86775571046077562880,62,1),
         ('HS',44352000,24,2),('McL',898128000,24,2),('He',4030387200,33,2),
         ('Ru',145926144000,36,1),('Suz',448345497600,43,2),('ON',460815505920,30,2),
         ('Co3',495766656000,42,1),('Co2',42305421312000,60,1),('Co1',4157774752065344000,101,1),
         ('Fi22',64561751654400,65,2),('Fi23',4089470473293004800,98,1),
         ("Fi24'",1255205709190661721292800,108,2),('HN',273030912000000,54,2),
         ('Ly',51765179004000000,53,1),('Th',90745943887872000,48,1),
         ('B',4154781481226426191177580544000000,184,1),
         ('M',808017424794512875886459904961710757005754368000000000,194,1)]
    rows=[]
    for name,N,k,out in raw:
        verified=next((r for r in computed if r['name']==name and r['evidence'].startswith('EXACT_COMPUTED')),None)
        if verified:assert (N,k)==(verified['order'],verified['classes'])
        r=group_row(name,N,k,'EXACT_COMPUTED' if verified else 'REFERENCE_TRANSCRIPTION_NOT_PRIMARY_VERIFIED')
        aut=next((r for r in computed if r['name']==name+':2'),None)
        r.update(outer_order=out,automorphism_order=N*out,
                 automorphism_classes=k if out==1 else aut['classes'] if aut else None,
                 automorphism_log_ratio=r['log_ratio'] if out==1 else aut['log_ratio'] if aut else None,
                 covers='All finite central extensions pass if the base group passes; exact cover k not retrieved')
        rows.append(r)
    save('sporadic_reference_checklist.json',dict(rows=rows,
         disclaimer='NOT a certified ATLAS lookup: uncomputed numbers are standard-reference transcriptions not independently sourced in this session. Do not use them to certify a new counterexample or extremum.',
         inequality_basis='All sporadic and automorphism cases follow from the supplied radical-free premise; central covers follow from the proved central-extension lemma.'))
    rr=[]
    for r in rows:
        order=rf'${r["order"]}$' if len(str(r['order']))<=24 else rf'${str(r["order"])}$'
        rr.append([esc(r['name']),order,r['classes'],f"{r['log_ratio']:.6f}",r['automorphism_classes'] if r['automorphism_classes'] is not None else '?','C' if r['evidence']=='EXACT_COMPUTED' else 'U'])
    table('sporadics.tex',['Group','Order','$k$','$a(G)$','$k(\mathrm{Aut})$','Grade'],rr,'lrrrcc')


def category_records(groups):
    rows=read('exotica.json')['rows']
    for r in read('quantum_low_rank.json')['rows']:
        rows.append(dict(name=r['name'],rank=r['rank'],dimension=r['dimension'],
                         dimension_float=float(r['dimension']),ratio=r['ratio'],evidence=r['certificate']))
    for r in groups:
        if r['classes']<=10:
            rows.append(dict(name='Rep('+r['name']+')',rank=r['classes'],dimension=str(r['order']),
                        dimension_float=float(r['order']),ratio=r['order']/C**(r['classes']-1),evidence=r['evidence']))
    # Include products within the searched low-rank catalog. One iteration
    # through increasing total rank includes all possible factorizations.
    for n in range(4,11):
        for a in range(2,n):
            if n%a:continue
            b=n//a
            if b<a:continue
            x=max((x for x in rows if x['rank']==a),key=lambda x:x['dimension_float'])
            y=max((x for x in rows if x['rank']==b),key=lambda x:x['dimension_float'])
            D=x['dimension_float']*y['dimension_float']
            rows.append(dict(name=x['name']+' x '+y['name'],rank=n,dimension='('+x['dimension']+')('+y['dimension']+')',
                         dimension_float=D,ratio=D/C**(n-1),evidence='PRODUCT_OF_CERTIFIED_PASSING_FACTORS'))
    maxima=[max((x for x in rows if x['rank']==n),key=lambda x:x['dimension_float']) for n in range(1,11)]
    save('category_records.json',dict(maxima=maxima,scope='Observed records; global maxima only for ranks <=4, with rank-four theorem supplied by user.',all_rows=rows))
    table('category_records.tex',['$r$','Largest checked example','$D$ (approx.)','$D/c^{r-1}$'],
          [[r['rank'],esc(r['name']),f"{r['dimension_float']:.9f}",f"{r['ratio']:.9f}"] for r in maxima],'rlrr')


def sources():
    base=Path('$AUTOTQFT_WORK/multiplicity-budget/scratch/lit')
    ids=['math_0203255','1309.4822','1310.7050','math_0203060','1910.12059','2102.13239',
         '1208.1500','1512.04288','1906.07397','2609.25185','1102.2631','1202.4396','1501.07324',
         '1810.06076','2108.01564','2407.15955','2608.20333','2609.26914','1501.07679','2305.09108']
    manifest=[]
    for id in ids:
        p=base/(id+'.txt');retained=OUT/'sources'/p.name
        raw=(p if p.exists() else retained).read_bytes();retained.write_bytes(raw)
        manifest.append(dict(arxiv=id.replace('math_','math/'),original_path=str(p),
                             copied_path='results/sources/'+p.name,sha256=hashlib.sha256(raw).hexdigest(),
                             grade='CACHED_PRIMARY_SOURCE_SELECTED_PASSAGES_INSPECTED'))
    save('literature_audit.json',dict(sources=manifest,external_attempts=[
         dict(method='curl',url='https://www.math.rwth-aachen.de/~Thomas.Breuer/ctbllib/',error='Could not resolve host'),
         dict(method='curl',url='https://arxiv.org/abs/2609.33272',error='Could not resolve host'),
         dict(method='browser',query='finite groups number conjugacy classes 14 Vera Lopez',error='unsupported Codex auth method: apikey')],
         unavailable=['arXiv:2609.33272 rank-four source','primary radical-free class-bound theorem',
             'ATLAS tables and sporadic cover tables','Vera-Lopez--Sangroniz k=7..14 classification tables',
             'JMNR primary text','EGNO book','Ostrik math/0111139 primary text','Bruillard et al. 1606.09270 primary text'],
         verified_citation_findings=['Ostrik rank two main theorem; Etingof appendix Theorem 3.1',
             'Ostrik rank three Theorem 1.1','BNRW Theorem 3.1, Lemma 3.14, Question 4.6',
             'LPW nonsimple dimension-7224 table','GI title explicitly concerns potential modular data',
             'Haagerup Theorem 1.5; EH full Morita class and Sections 2.1--2.4',
             'Near-integral fusion Figure 8 supplies the complete k<=6 group list'],
         novelty='UNESTABLISHED; related rank-dimension questions and weaker/family bounds found; no equivalent formula identified in selected cached passages.'))


if __name__=='__main__':
    data=gather_groups();sporadics(data);category_records(data);sources()
    print('Computed group rows:',len(data))
    for r in read('category_records.json')['maxima']:print(r['rank'],r['name'],r['dimension_float'],r['ratio'])
