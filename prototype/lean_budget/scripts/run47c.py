import sys, time
sys.path.insert(0,'.')
import integral_program as ip
from metric_groups import metric_groups
N,k=4,7
n=int(sys.argv[1])
for A in [(4,),(2,2)]:
  for tw in metric_groups(A):
    ZK=[(1,r) for r in tw]
    for eps in [1,-1]:
      for nu2 in [1,-1]:
        t=time.time()
        res=ip.csearch(N,k,ZK,n,eps,nu2,verbose=True,want=1)
        print(A, sorted(set(tw)), eps, nu2, res[0], res[1] if res[0]!='feasible' else res[1][0], round(time.time()-t,1), flush=True)
