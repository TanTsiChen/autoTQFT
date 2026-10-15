"""Run izumi_lm over all discrete data of the given character branches (numerical exploration)."""
import sys, json, math, itertools, subprocess
from multiprocessing import Pool
from z6k4_branches import patterns

BIN = '/tmp/izumi_lm'

def discrete(n, k, eps, e, bar):
    reps = [t for t in range(k) if bar[t] >= t]
    seen = set()
    for ch in itertools.product(range(3), repeat=len(reps)):
        cidx = [0]*k
        for t, x in zip(reps, ch):
            cidx[t] = x; cidx[bar[t]] = x
        key = tuple(sorted((e[t], cidx[t], bar[t] == t) for t in range(k)))
        if key in seen: continue
        seen.add(key)
        yield cidx

def job(a):
    n, k, eps, e, bar, alpha, cidx, starts, maxit, seed = a
    args = [BIN, str(n), str(k), str(alpha), str(eps)] + list(map(str, e)) + list(map(str, bar)) + list(map(str, cidx)) + [str(starts), str(maxit), str(seed)]
    out = subprocess.run(args, capture_output=True, text=True).stdout
    res = [l for l in out.splitlines() if l.startswith('RESULT')]
    head = [l for l in out.splitlines() if l.startswith('vars')]
    return dict(eps=eps, e=e, bar=bar, alpha=alpha, cidx=cidx, head=head[0] if head else '', result=res[0] if res else out[-200:])

if __name__ == '__main__':
    n, k, starts, maxit, procs = map(int, sys.argv[1:6])
    keep = json.loads(sys.argv[6]) if len(sys.argv) > 6 else None
    jobs = []
    for eps, e, bar in patterns(n, k):
        if keep is not None and [eps, list(e)] not in keep: continue
        for alpha in [x for x in range(1, n) if math.gcd(x, n) == 1]:
            for cidx in discrete(n, k, eps, e, bar):
                jobs.append((n, k, eps, e, bar, alpha, cidx, starts, maxit, 12345))
    print(len(jobs), 'jobs', flush=True)
    with Pool(procs) as p:
        for r in p.imap_unordered(job, jobs):
            print(json.dumps(r), flush=True)
