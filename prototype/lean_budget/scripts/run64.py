import sys
sys.path.insert(0,'.')
from integral_driver import run_pair
from zk_catalog import pointed, S3_all
n=int(sys.argv[1]); which=sys.argv[2]
cands = pointed([(2,),(3,)]) if which=='Z6' else S3_all()
cands=[c for c in cands if all((r*n).denominator==1 for d,r in c[1])]
print([c[0] for c in cands], flush=True)
with open(f'frontier_data/integral_6_4_{which}_n{n}.jsonl','w') as out:
    run_pair(6,4,cands,n,out)
