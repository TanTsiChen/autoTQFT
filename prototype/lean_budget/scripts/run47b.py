import sys
sys.path.insert(0,'.')
import integral_program as ip
from metric_groups import metric_groups
N,k=4,7
tw=metric_groups((4,))[2]
ZK=[(1,r) for r in tw]
P=ip.Programme(N,k,ZK,80,1,1)
import time
for g in [4,5,8,10,16,20,40]:
    t=time.time()
    c=P.candidates(g, 42)
    print(g,len(c),time.time()-t, flush=True)
