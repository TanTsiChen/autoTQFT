import sys
sys.path.insert(0,'.')
from integral_driver import run_pair
from metric_groups import metric_groups
n=150
cands=[]
for i,tw in enumerate(metric_groups((5,))):
    if i>0 and all((r*n).denominator==1 for r in tw):
        cands.append((f"Z5 centre #{i} twists {sorted(set(str(r) for r in tw))}", [(1,r) for r in tw]))
with open(f'frontier_data/integral_5_8_twisted_n{n}.jsonl','w') as out:
    run_pair(5,8,cands,n,out)
