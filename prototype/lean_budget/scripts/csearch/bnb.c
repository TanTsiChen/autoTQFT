/* LP-based branch and bound for the integral programme (exploratory tool, floating-point LP
   used only for bounding; every reported point is checked in exact integer arithmetic here and
   re-verified exactly by the Python caller).
   Find integer lam_i in [-B_i, B_i] with m_e = (base_e + sum_i lam_i c_{i,e}) / D integral and
   m_e >= L_e for all e.  Input format as dfs.c.  Argument: max nodes. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
typedef long long ll;
int n, nv; ll D; int **allow; int *nallow; ll *aoff; /* allowed-value bitmaps */
int n_, dummy_;
 long maxsol, nsol = 0; ll *base, *L, **c; long long nodes = 0, maxnodes = 50000000LL;
double **Cf; double *rf; /* constraint sum Cf[e][i] lam_i >= rf[e] */

/* ---------- dense two-phase simplex ----------
   maximize obj.y  s.t. A y <= b (rows m), y >= 0.  Returns 1 optimal (value in *val),
   0 infeasible, 2 unbounded. */
static double *T = NULL; static int Tcap = 0;
#define TT(i, j) T[(size_t)(i) * (W) + (j)]
static int simplex(int m, int k, double *A, double *b, double *obj, double *val) {
  /* tableau columns: k vars, m slacks, m artificials, rhs */
  int W = k + 2 * m + 1;
  int R = m + 2; /* rows: m constraints, phase-2 obj, phase-1 obj */
  size_t need = (size_t)R * W;
  if (need > (size_t)Tcap) { free(T); T = malloc(sizeof(double) * need); Tcap = need; }
  memset(T, 0, sizeof(double) * need);
  int *basis = malloc(sizeof(int) * m);
  for (int i = 0; i < m; i++) {
    double sg = b[i] < 0 ? -1.0 : 1.0;
    for (int j = 0; j < k; j++) TT(i, j) = sg * A[(size_t)i * k + j];
    TT(i, k + i) = sg;
    TT(i, W - 1) = sg * b[i];
    if (sg < 0) { TT(i, k + m + i) = 1.0; basis[i] = k + m + i; }
    else basis[i] = k + i;
  }
  /* phase-2 objective row (minimize -obj) */
  for (int j = 0; j < k; j++) TT(m, j) = -obj[j];
  /* phase-1 objective: minimize sum artificials -> row = -(sum of rows with artificials) */
  for (int i = 0; i < m; i++) if (basis[i] >= k + m)
    for (int j = 0; j < W; j++) if (j < k + m || j == W - 1) TT(m + 1, j) -= TT(i, j);
  for (int phase = 1; phase <= 2; phase++) {
    int orow = phase == 1 ? m + 1 : m;
    int ncols = phase == 1 ? k + 2 * m : k + m;
    for (int it = 0; it < 20000; it++) {
      int enter = -1; double best = -1e-9;
      for (int j = 0; j < ncols; j++) if (TT(orow, j) < best) { best = TT(orow, j); enter = j; break; } /* Bland */
      if (enter < 0) break;
      int leave = -1; double br = 0;
      for (int i = 0; i < m; i++) {
        double a = TT(i, enter);
        if (a > 1e-9) { double r = TT(i, W - 1) / a;
          if (leave < 0 || r < br - 1e-12 || (fabs(r - br) <= 1e-12 && basis[i] < basis[leave])) { br = r; leave = i; } }
      }
      if (leave < 0) { free(basis); return 2; }
      double pv = TT(leave, enter);
      for (int j = 0; j < W; j++) TT(leave, j) /= pv;
      for (int i = 0; i < R; i++) if (i != leave) {
        double f = TT(i, enter);
        if (f != 0.0) for (int j = 0; j < W; j++) TT(i, j) -= f * TT(leave, j);
      }
      basis[leave] = enter;
    }
    if (phase == 1) {
      if (TT(m + 1, W - 1) < -1e-7) { free(basis); return 0; }
      /* drive artificials out (degenerate) */
      for (int i = 0; i < m; i++) if (basis[i] >= k + m) {
        int e = -1;
        for (int j = 0; j < k + m; j++) if (fabs(TT(i, j)) > 1e-9) { e = j; break; }
        if (e < 0) continue;
        double pv = TT(i, e);
        for (int j = 0; j < W; j++) TT(i, j) /= pv;
        for (int r = 0; r < R; r++) if (r != i) { double f = TT(r, e);
          if (f != 0.0) for (int j = 0; j < W; j++) TT(r, j) -= f * TT(i, j); }
        basis[i] = e;
      }
    }
  }
  *val = TT(m, W - 1);
  free(basis);
  return 1;
}

/* LP bound for lam_v: dir=+1 max, -1 min, given box lo..hi. returns 0 if infeasible */
static int lpbound(ll *lo, ll *hi, int v, int dir, double *out) {
  int k = nv, m = n + nv;
  double *A = calloc((size_t)m * k, sizeof(double)), *b = malloc(sizeof(double) * m), *obj = calloc(k, sizeof(double));
  for (int e = 0; e < n; e++) {
    double s = 0;
    for (int i = 0; i < nv; i++) { A[(size_t)e * k + i] = -Cf[e][i]; s += Cf[e][i] * (double)lo[i]; }
    b[e] = s - rf[e];
  }
  for (int i = 0; i < nv; i++) { A[(size_t)(n + i) * k + i] = 1.0; b[n + i] = (double)(hi[i] - lo[i]); }
  obj[v] = dir;
  double val;
  int st = simplex(m, k, A, b, obj, &val);
  free(A); free(b); free(obj);
  if (st == 0) return 0;
  if (st == 2) { *out = dir > 0 ? (double)hi[v] : (double)lo[v]; return 1; }
  *out = dir > 0 ? (double)lo[v] + val : (double)lo[v] - val;
  return 1;
}

static int allowed(int i, ll v) {
  if (!allow[i]) return 1;
  ll idx = v - aoff[i];
  if (idx < 0 || idx >= nallow[i]) return 0;
  return allow[i][idx];
}
static int snap(ll *lo, ll *hi) {
  for (int i = 0; i < nv; i++) if (allow[i]) {
    while (lo[i] <= hi[i] && !allowed(i, lo[i])) lo[i]++;
    while (hi[i] >= lo[i] && !allowed(i, hi[i])) hi[i]--;
    if (lo[i] > hi[i]) return 0;
  }
  return 1;
}
static ll fdiv(ll a, ll b) { ll q = a / b; if ((a % b != 0) && ((a < 0) != (b < 0))) q--; return q; }
static ll cdiv(ll a, ll b) { return -fdiv(-a, b); }
static int propagate(ll *lo, ll *hi) {
  int changed = 1, it = 0;
  while (changed && it < 30) {
    changed = 0; it++;
    for (int e = 0; e < n; e++) {
      ll maxs = base[e];
      for (int i = 0; i < nv; i++) { ll ci = c[i][e]; maxs += ci > 0 ? ci * hi[i] : ci * lo[i]; }
      ll need = L[e] * D;
      if (maxs < need) return 0;
      ll slack = maxs - need;
      for (int i = 0; i < nv; i++) {
        ll ci = c[i][e]; if (ci == 0 || lo[i] == hi[i]) continue;
        if (ci > 0) { ll nl = cdiv(ci * hi[i] - slack, ci);
          if (nl > lo[i]) { lo[i] = nl; changed = 1; if (lo[i] > hi[i]) return 0; } }
        else { ll nh = fdiv(ci * lo[i] - slack, ci);
          if (nh < hi[i]) { hi[i] = nh; changed = 1; if (lo[i] > hi[i]) return 0; } }
      }
    }
  }
  return 1;
}

static void bnb(ll *lo, ll *hi) {
  if (nsol >= maxsol || nodes > maxnodes) return;
  nodes++;
  if (!snap(lo, hi)) return;
  if (!propagate(lo, hi)) return;
  if (!snap(lo, hi)) return;
  /* LP tightening of all free variables */
  for (int pass = 0; pass < 2; pass++) {
    int any = 0;
    for (int v = 0; v < nv; v++) if (lo[v] < hi[v]) {
      double mx, mn;
      if (!lpbound(lo, hi, v, 1, &mx)) return;
      if (!lpbound(lo, hi, v, -1, &mn)) return;
      ll nl = (ll)ceil(mn - 1e-6), nh = (ll)floor(mx + 1e-6);
      if (nl > lo[v]) { lo[v] = nl; any = 1; }
      if (nh < hi[v]) { hi[v] = nh; any = 1; }
      if (lo[v] > hi[v]) return;
    }
    if (!any) break;
    if (!snap(lo, hi)) return;
    if (!propagate(lo, hi)) return;
    if (!snap(lo, hi)) return;
  }
  int best = -1; ll bd = -1;
  for (int i = 0; i < nv; i++) if (lo[i] < hi[i]) { ll d = hi[i] - lo[i]; if (best < 0 || d < bd) { best = i; bd = d; } }
  if (best < 0) {
    for (int e = 0; e < n; e++) { ll s = base[e]; for (int i = 0; i < nv; i++) s += c[i][e] * lo[i];
      if (s % D != 0 || s < L[e] * D) return; }
    for (int j = 0; j < nv; j++) printf("%lld ", lo[j]);
    printf("\n"); fflush(stdout); nsol++; return;
  }
  ll *lo2 = malloc(sizeof(ll) * nv), *hi2 = malloc(sizeof(ll) * nv);
  if (bd <= 6) {
    for (ll v = lo[best]; v <= hi[best]; v++) {
      if (!allowed(best, v)) continue;
      memcpy(lo2, lo, sizeof(ll) * nv); memcpy(hi2, hi, sizeof(ll) * nv);
      lo2[best] = hi2[best] = v;
      bnb(lo2, hi2);
      if (nsol >= maxsol || nodes > maxnodes) break;
    }
  } else {
    ll mid = lo[best] + bd / 2;
    memcpy(lo2, lo, sizeof(ll) * nv); memcpy(hi2, hi, sizeof(ll) * nv);
    hi2[best] = mid; bnb(lo2, hi2);
    if (!(nsol >= maxsol || nodes > maxnodes)) {
      memcpy(lo2, lo, sizeof(ll) * nv); memcpy(hi2, hi, sizeof(ll) * nv);
      lo2[best] = mid + 1; bnb(lo2, hi2);
    }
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
  allow = calloc(nv + 1, sizeof(int *)); nallow = calloc(nv + 1, sizeof(int)); aoff = calloc(nv + 1, sizeof(ll));
  for (int i = 0; i < nv; i++) { ll B; c[i] = malloc(sizeof(ll) * n); scanf("%lld", &B); lo[i] = -B; hi[i] = B;
    for (int e = 0; e < n; e++) scanf("%lld", &c[i][e]);
    int na; scanf("%d", &na);
    if (na >= 0) { allow[i] = calloc(2 * B + 1, sizeof(int)); nallow[i] = 2 * B + 1; aoff[i] = -B;
      for (int t = 0; t < na; t++) { ll v; scanf("%lld", &v); if (v >= -B && v <= B) allow[i][v + B] = 1; } } }
  Cf = malloc(sizeof(double *) * n); rf = malloc(sizeof(double) * n);
  for (int e = 0; e < n; e++) { Cf[e] = malloc(sizeof(double) * nv);
    for (int i = 0; i < nv; i++) Cf[e][i] = (double)c[i][e] / (double)D;
    rf[e] = (double)L[e] - (double)base[e] / (double)D; }
  bnb(lo, hi);
  fprintf(stderr, "solutions %ld nodes %lld %s\n", nsol, nodes, nodes > maxnodes ? "CAPPED" : "complete");
  return 0;
}
