"""Independent checks of stored exact certificates and evidence labels.

Reconstructs every moment and prefix. Recomputes the negative coefficient
sum by direct pairs for small supports, rather than the production sweep.
Cross-checks the optimized real-order evaluator against the round-1 version.
Verifies the large-support tail by independently determining the cut sets
using a single exact ordering of the union of supports.
"""
from pathlib import Path
from collections import Counter
from functools import cmp_to_key
from hashlib import sha256
import json
import sympy as s
from spectra import Cyclo,FastOrderedReal,OrderedReal,moment

R=Path('results');rows=[]
for name in ['exceptional','group_centres','diagonals','galois_controls','formal_controls']:
    rows.extend(json.loads((R/(name+'.json')).read_text()))
rows.append(json.loads((R/'fusion_analogue.json').read_text()))
fields={};orders={};oldorders={};direct_pairs=0;prefixes=0;sign_crosschecks=0;records=[]
for rec in rows:
    cc=rec['certificate'];n=cc['field_order']
    if n not in fields:fields[n]=Cyclo(n);orders[n]=FastOrderedReal(fields[n]);oldorders[n]=OrderedReal(fields[n])
    F=fields[n];O=orders[n]
    P=Counter({F.parse(e['base']):e['multiplicity'] for e in rec['parent_spectrum']})
    Q=Counter({F.parse(e['base']):e['multiplicity'] for e in rec['child_spectrum']})
    assert sum(P.values())==rec['parent_rank'] and sum(Q.values())==rec['child_rank']
    assert all(m>0 and isinstance(m,int) and O.sign(v)>0 for v,m in list(P.items())+list(Q.items()))
    for t in range(4):
        assert moment(P,t,F)==F.parse(rec['Z_parent'][t])
        assert moment(Q,t,F)==F.parse(rec['Z_child'][t])
    for t in range(3):
        assert moment(P,t+1,F)*moment(Q,t,F)-moment(P,t,F)*moment(Q,t+1,F)==F.parse(rec['cross_g1_to_g3'][t])
    if P==Q:
        assert cc['status']=='PASS';records.append({'name':rec['name'],'verified':'identity'});continue
    if 'top' not in cc:
        # Galois examples may have been saved by the fully grouped routine.
        coeff={}
        for p,mp in P.items():
            for q,mq in Q.items():coeff[p*q]=coeff.get(p*q,F.K.zero)+mp*mq*(p-q)
        assert cc['status']=='PASS' and all(O.sign(v)>=0 for v in coeff.values())
        records.append({'name':rec['name'],'verified':'nonnegative grouped coefficients'});continue
    union=sorted(set(P)|set(Q),key=cmp_to_key(lambda a,b:O.sign(a-b)));positions={v:i for i,v in enumerate(union)}
    u=max(P,key=positions.get);v=max(Q,key=positions.get)
    top=u*v;c=P[u]*Q[v]*(u-v)
    assert top==F.parse(cc['top']) and c==F.parse(cc['top_coefficient']) and O.sign(c)>0
    B=F.K.zero;b=None;last_p=None
    for p,mp in P.items():
        for q,mq in Q.items():
            if positions[p]<positions[q]:
                B+=mp*mq*(q-p)
                if last_p is None or positions[p]>positions[last_p]:last_p=p
    if last_p is not None:b=last_p*v
    direct_pairs+=len(P)*len(Q)
    assert B==F.parse(cc['negative_sum'])
    assert (b is None and cc['negative_max'] is None) or (b is not None and b==F.parse(cc['negative_max']))
    T=cc['tail_T'];res=c if b is None else c-B*(b/top)**T
    assert res==F.parse(cc['tail_residual']) and O.sign(res)>=0
    if b is not None:assert O.sign(top-b)>0
    fail=[]
    assert len(cc['prefix'])==T
    for t,value in enumerate(cc['prefix']):
        delta=moment(P,t+1,F)*moment(Q,t,F)-moment(P,t,F)*moment(Q,t+1,F)
        assert delta==F.parse(value)
        if O.sign(delta)<0:fail.append(t+1)
        prefixes+=1
    assert (cc['status']=='PASS')==(not bool(fail))
    if fail:assert cc['first_failing_g']==fail[0]
    # Direct expanded polynomial and independent sign evaluator on small spectra.
    if len(P)*len(Q)<=120:
        for t in [0,1,2]:
            delta=sum((mp*mq*(p-q)*(p*q)**t for p,mp in P.items() for q,mq in Q.items()),F.K.zero)
            assert delta==moment(P,t+1,F)*moment(Q,t,F)-moment(P,t,F)*moment(Q,t+1,F)
        for p in list(P)[:2]:
            for q in list(Q)[:2]:
                assert O.sign(p-q)==oldorders[n].sign(p-q);sign_crosschecks+=1
    records.append({'name':rec['name'],'verified':'exact prefix and tail','status':cc['status'],'tail_T':T})
# Galois control equality of entire multisets, stronger than finite moments.
base={r['name']:r for r in json.loads((R/'exceptional.json').read_text())}
for rec in json.loads((R/'galois_controls.json').read_text()):
    for side in ['parent_spectrum','child_spectrum']:
        def asmap(a):return {e['base']:e['multiplicity'] for e in a}
        assert asmap(rec[side])==asmap(base[rec['source_operation']][side])
# Aggregate count and distinction between category and formal tests.
meta=json.loads((R/'round2_metadata.json').read_text())
assert meta['unitary_records']==122 and meta['subgroup_normal_pairs']==329
assert len(rows)==157
assert len(Path('final_message.md').read_text())<3500
inputs={str(p):sha256(p.read_bytes()).hexdigest() for p in sorted(Path('inputs').rglob('*')) if p.is_file() and '__pycache__' not in str(p)}
report=dict(status='PASS',records_verified=len(rows),direct_spectral_pairs=direct_pairs,prefix_values=prefixes,
            independent_sign_crosschecks=sign_crosschecks,Galois_multisets_identical=True,
            fusion_associativity_triples=json.loads((R/'fusion_analogue.json').read_text())['associativity_triples'],
            environment='<local-python-env>',sympy=s.__version__,input_sha256=inputs,records=records)
(R/'audit.json').write_text(json.dumps(report,indent=2)+'\n')
print({k:v for k,v in report.items() if k not in ['records','input_sha256']})
