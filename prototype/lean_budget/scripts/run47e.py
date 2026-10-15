import sys
sys.path.insert(0,'.')
import integral_program as ip
from metric_groups import metric_groups
N,k=4,7
tw=metric_groups((4,))[2]
ZK=[(1,r) for r in tw]
res=ip.csearch(N,k,ZK,80,1,1,want=5)
print(res[0])
for lam,m in res[1]:
    S=ip.explicit_config(res[3],m)
    print(ip.check_explicit(res[3],S))
