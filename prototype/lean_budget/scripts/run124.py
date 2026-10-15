import sys
sys.path.insert(0,'.')
from integral_driver import run_pair
from zk_catalog import *
n=int(sys.argv[1]); which=sys.argv[2]
if which=='Z12': cands = pointed([(4,),(3,)])
elif which=='Z2Z6': cands = pointed([(2,2),(3,)])
else: cands=[('D(A4)',A4_untwisted()),('D(D12)',D12_untwisted())]+[(f'D^w(Dic3) r={r} (model)',Dic3_twisted(r)) for r in range(12)]
cands=[c for c in cands if all((r*n).denominator==1 for d,r in c[1])]
print([c[0] for c in cands], flush=True)
with open(f'frontier_data/integral_12_4_{which}_n{n}.jsonl','w') as out:
    run_pair(12,4,cands,n,out)
