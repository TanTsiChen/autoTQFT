import sys, math, json, itertools
from multiprocessing import Pool
from z6k4_pointwise import decide, discrete_data
from z6k4_branches import patterns
from z6k4_positivity import tbracket

def job(args):
    n,k,eps,e,bar,eps_t,alpha,cidx = args
    try:
        st = decide(n,k,e,bar,eps_t,alpha,cidx)
    except AssertionError as ex:
        st = 'skip:'+str(ex)
    return (eps,e,bar,alpha,tuple(cidx),st)

if __name__=='__main__':
    n,k = int(sys.argv[1]), int(sys.argv[2])
    pats = patterns(n,k)
    if len(sys.argv) > 3:
        keep = json.loads(sys.argv[3])
        pats = [p for p in pats if [p[0], list(p[1])] in keep]
    jobs=[]
    for eps,e,bar in pats:
        for alpha in [a for a in range(1,n) if math.gcd(a,n)==1]:
            seen=set()
            for eps_t,cidx in discrete_data(n,k,eps,e,bar):
                key = tuple(sorted((e[t], cidx[t], bar[t]==t) for t in range(k)))
                if key in seen: continue
                seen.add(key)
                jobs.append((n,k,eps,e,bar,eps_t,alpha,cidx))
    print(len(jobs),'jobs',flush=True)
    with Pool(8) as p:
        for r in p.imap_unordered(job, jobs):
            print(json.dumps(r), flush=True)
