/* Integer search with interval bounds propagation (exploratory tool).
   Find integer lam_i in [-B_i, B_i] with m_e = (base_e + sum_i lam_i c_{i,e}) / D integral and
   >= L_e for all e.  Same input format as dfs.c.  Dynamic variable ordering (smallest domain). */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef long long ll;
int n, nv; ll D; long maxsol, nsol = 0; ll *base, *L, **c; long long nodes = 0, maxnodes = 2000000000LL;
static ll fdiv(ll a, ll b) { ll q = a / b; if ((a % b != 0) && ((a < 0) != (b < 0))) q--; return q; }
static ll cdiv(ll a, ll b) { return -fdiv(-a, b); }
/* propagate: lo,hi arrays; fixed vars have lo==hi. returns 0 if infeasible */
static int propagate(ll *lo, ll *hi) {
  int changed = 1, it = 0;
  while (changed && it < 50) {
    changed = 0; it++;
    for (int e = 0; e < n; e++) {
      /* need base_e + sum c_ie lam_i >= L_e D */
      ll maxs = base[e];
      for (int i = 0; i < nv; i++) { ll ci = c[i][e]; maxs += ci > 0 ? ci * hi[i] : ci * lo[i]; }
      ll need = L[e] * D;
      if (maxs < need) return 0;
      ll slack = maxs - need;
      for (int i = 0; i < nv; i++) {
        ll ci = c[i][e]; if (ci == 0 || lo[i] == hi[i]) continue;
        /* contribution can drop by at most slack from its max */
        if (ci > 0) { /* ci*lam >= ci*hi - slack */
          ll nl = cdiv(ci * hi[i] - slack, ci);
          if (nl > lo[i]) { lo[i] = nl; changed = 1; if (lo[i] > hi[i]) return 0; }
        } else { ll nh = fdiv(ci * lo[i] - slack, ci);
          if (nh < hi[i]) { hi[i] = nh; changed = 1; if (lo[i] > hi[i]) return 0; } }
      }
    }
  }
  return 1;
}
static void dfs(ll *lo, ll *hi) {
  if (nsol >= maxsol || nodes > maxnodes) return;
  nodes++;
  if (!propagate(lo, hi)) return;
  int best = -1; ll bd = -1;
  for (int i = 0; i < nv; i++) if (lo[i] < hi[i]) { ll d = hi[i] - lo[i]; if (best < 0 || d < bd) { best = i; bd = d; } }
  if (best < 0) {
    for (int e = 0; e < n; e++) { ll s = base[e]; for (int i = 0; i < nv; i++) s += c[i][e] * lo[i];
      if (s % D != 0 || s < L[e] * D) return; }
    for (int j = 0; j < nv; j++) printf("%lld ", lo[j]);
    printf("\n"); fflush(stdout); nsol++; return;
  }
  ll *lo2 = malloc(sizeof(ll) * nv), *hi2 = malloc(sizeof(ll) * nv);
  for (ll v = lo[best]; v <= hi[best]; v++) {
    memcpy(lo2, lo, sizeof(ll) * nv); memcpy(hi2, hi, sizeof(ll) * nv);
    lo2[best] = hi2[best] = v;
    dfs(lo2, hi2);
    if (nsol >= maxsol || nodes > maxnodes) break;
  }
  free(lo2); free(hi2);
}
int main(int argc, char **argv) {
  if (argc > 1) maxnodes = atoll(argv[1]);
  if (scanf("%d %d %lld %ld", &n, &nv, &D, &maxsol) != 4) return 1;
  base = malloc(sizeof(ll) * n); L = malloc(sizeof(ll) * n);
  ll *lo = malloc(sizeof(ll) * (nv + 1)), *hi = malloc(sizeof(ll) * (nv + 1));
  c = malloc(sizeof(ll *) * (nv + 1));
  for (int e = 0; e < n; e++) scanf("%lld", &base[e]);
  for (int e = 0; e < n; e++) scanf("%lld", &L[e]);
  for (int i = 0; i < nv; i++) { ll B; c[i] = malloc(sizeof(ll) * n); scanf("%lld", &B); lo[i] = -B; hi[i] = B;
    for (int e = 0; e < n; e++) scanf("%lld", &c[i][e]); }
  dfs(lo, hi);
  fprintf(stderr, "solutions %ld nodes %lld %s\n", nsol, nodes, nodes > maxnodes ? "CAPPED" : "complete");
  return 0;
}
