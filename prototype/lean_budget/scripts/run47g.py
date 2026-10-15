import sys
sys.path.insert(0,'.')
from integral_driver import run_pair
from zk_catalog import pointed
cands = pointed([(4,)]) + [(l.replace('pointed','pointed Z2^2'),z) for l,z in pointed([(2,2)])]
with open('frontier_data/integral_4_7_n80.jsonl','w') as out:
    run_pair(4,7,cands,80,out)
