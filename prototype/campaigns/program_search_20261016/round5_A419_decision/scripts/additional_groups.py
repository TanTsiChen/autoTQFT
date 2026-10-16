"""Small alternating groups and a third sporadic permutation realization."""
import sys
from groups import cyc, closure, conjugacy
from common import group_row, save
from math import factorial

rows=[]
for n in range(5,9):
    gs=[cyc(n,(0,1,2))]
    gs.append(cyc(n,tuple(range(n))) if n%2 else cyc(n,tuple(range(1,n))))
    els=closure(gs);assert len(els)==factorial(n)//2
    k,sizes=conjugacy(els,gs)
    rows.append(group_row('A'+str(n),len(els),k,'EXACT_COMPUTED_PERMUTATION_ORBITS',class_sizes=sizes))
gs=[cyc(12,tuple(range(11))),cyc(12,(2,6,10,7),(3,9,4,5)),
    cyc(12,(0,11),(1,10),(2,5),(3,7),(4,8),(6,9))]
els=closure(gs);assert len(els)==95040
k,sizes=conjugacy(els,gs)
rows.append(group_row('M12',len(els),k,'EXACT_COMPUTED_PERMUTATION_ORBITS',
                      generators=[list(g) for g in gs],class_sizes=sizes))
save('additional_groups.json',rows)
for r in rows:print(r['name'],r['order'],r['classes'],r['log_ratio'])
