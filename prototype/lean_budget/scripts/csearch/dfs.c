/* Integer DFS for the integral programme: find integer lam_i in [-B_i, B_i] with
   m_e = (base_e + sum_i lam_i c_{i,e}) / D integral and >= L_e for all e.
   Input (stdin): n nv D maxsol ; base[n] ; L[n] ; then per var: B c[n].
   Output: one line per solution: lam_0 ... lam_{nv-1}. Exploratory tool. */
#include <stdio.h>
#include <stdlib.h>
typedef long long ll;
int n, nv; ll D; long maxsol, nsol = 0; ll *base, *L, *B, **c, **sufmax; ll *lam;
ll **cur;
static void dfs(int i) {
  if (nsol >= maxsol) return;
  ll *cu = cur[i];
  for (int e = 0; e < n; e++) if (cu[e] + sufmax[i][e] < L[e] * D) return;
  if (i == nv) {
    for (int e = 0; e < n; e++) { if (cu[e] % D != 0) return; }
    for (int j = 0; j < nv; j++) printf("%lld ", lam[j]);
    printf("\n"); nsol++; return;
  }
  ll *nx = cur[i + 1]; ll *ci = c[i];
  for (ll l = -B[i]; l <= B[i]; l++) {
    for (int e = 0; e < n; e++) nx[e] = cu[e] + l * ci[e];
    lam[i] = l; dfs(i + 1);
    if (nsol >= maxsol) return;
  }
}
int main() {
  if (scanf("%d %d %lld %ld", &n, &nv, &D, &maxsol) != 4) return 1;
  base = malloc(sizeof(ll) * n); L = malloc(sizeof(ll) * n); B = malloc(sizeof(ll) * (nv + 1));
  c = malloc(sizeof(ll *) * (nv + 1)); sufmax = malloc(sizeof(ll *) * (nv + 1));
  cur = malloc(sizeof(ll *) * (nv + 1)); lam = malloc(sizeof(ll) * (nv + 1));
  for (int e = 0; e < n; e++) scanf("%lld", &base[e]);
  for (int e = 0; e < n; e++) scanf("%lld", &L[e]);
  for (int i = 0; i < nv; i++) { c[i] = malloc(sizeof(ll) * n); scanf("%lld", &B[i]);
    for (int e = 0; e < n; e++) scanf("%lld", &c[i][e]); }
  for (int i = 0; i <= nv; i++) { sufmax[i] = calloc(n, sizeof(ll)); cur[i] = calloc(n, sizeof(ll)); }
  for (int i = nv - 1; i >= 0; i--) for (int e = 0; e < n; e++) {
    ll a = c[i][e] < 0 ? -c[i][e] : c[i][e]; sufmax[i][e] = sufmax[i + 1][e] + a * B[i]; }
  for (int e = 0; e < n; e++) cur[0][e] = base[e];
  dfs(0);
  fprintf(stderr, "solutions %ld\n", nsol);
  return 0;
}
