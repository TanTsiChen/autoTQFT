"""Independent direct enumeration of every elementary subgroup of W(D6).

Integer bitsets encode subgroups of the 752-element involution set.
The enumeration uses no GAP subgroup or conjugacy algorithms.
"""
import ast
from collections import Counter, deque
import csv
from itertools import permutations
import json
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
identity=tuple(range(12))


def compose(p,q):return tuple(p[q[i]] for i in range(12))


def inverse(p):return tuple(p.index(i) for i in range(12))


def elements(bits):
    while bits:
        bit=bits&-bits
        yield bit.bit_length()-1
        bits^=bit


full=[]
for p in permutations(range(6)):
    for v in range(64):
        if v.bit_count()%2:continue
        positive=tuple(p[i]+6*((v >> p[i])&1) for i in range(6))
        full.append(positive+tuple((x+6)%12 for x in positive))
assert len(set(full))==23040
involutions=[p for p in full if compose(p,p)==identity]
assert involutions[0]==identity and len(involutions)==752
index={p:i for i,p in enumerate(involutions)}
products=np.full((752,752),65535,dtype=np.uint16)
commuting=[]
for i,p in enumerate(involutions):
    bits=0
    for j,q in enumerate(involutions):
        k=index.get(compose(p,q))
        if k is not None:
            products[i,j]=k;bits|=1 << j
    commuting.append(bits)
assert np.array_equal(products,products.T)
all_bits=(1 << 752)-1
groups={1:()};queue=deque([1])
while queue:
    H=queue.popleft();basis=groups[H];candidates=all_bits^H
    for g in basis:candidates &= commuting[g]
    hlist=list(elements(H))
    while candidates:
        g=(candidates&-candidates).bit_length()-1
        coset=sum(1 << int(products[g,h]) for h in hlist)
        assert coset.bit_count()==len(hlist) and not(coset&H)
        candidates &= ~coset
        K=H|coset
        if K not in groups:
            groups[K]=basis+(g,);queue.append(K)
assert len(groups)==50969

cycle=(1,2,3,4,5,0,7,8,9,10,11,6)
swap=(1,0,2,3,4,5,7,6,8,9,10,11)
signs=(6,7,2,3,4,5,0,1,8,9,10,11)
conjugations=[]
for p in (cycle,swap,signs):
    ip=inverse(p)
    conjugations.append([1 << index[compose(compose(p,q),ip)] for q in involutions])
unseen=set(groups);classes=[];which={}
while unseen:
    H=min(unseen,key=lambda x:(x.bit_count(),x));orbit={H};queue=deque([H])
    while queue:
        K=queue.popleft();ks=list(elements(K))
        for action in conjugations:
            image=sum(action[j] for j in ks)
            if image not in orbit:orbit.add(image);queue.append(image)
    assert orbit<=unseen
    unseen-=orbit
    i=len(classes)
    which.update({K:i for K in orbit})
    classes.append(dict(rank=len(groups[H]),class_size=len(orbit)))
assert len(classes)==290
gap_seen=set()
for row in csv.DictReader((ROOT/'results/round6_complement_outer_gap.tsv').open(),delimiter='\t'):
    gens=[tuple(x-1 for x in p) for p in ast.literal_eval(row['generators'])]
    H=1
    for p in gens:
        g=index[p]
        H|=sum(1 << int(products[g,h]) for h in list(elements(H)))
    i=which[H]
    assert i not in gap_seen;gap_seen.add(i)
    assert classes[i]['class_size']==int(row['class_size'])
    assert classes[i]['rank']==int(row['rank'])
assert len(gap_seen)==290
out=dict(status='PASS',group_order=23040,nonidentity_involutions=751,
    all_elementary_subgroups=len(groups),full_conjugacy_classes=len(classes),
    classes_by_rank=dict(Counter(row['rank'] for row in classes)),
    subgroups_by_rank=dict(Counter(len(v) for v in groups.values())),
    all_GAP_representatives_matched_once=True,all_GAP_class_sizes_agree=True,
    scope='Independent finite-group verification only; no VOA twisted-module anomaly is computed')
(ROOT/'results/round6_complement_enumeration.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
