// Numerical probe of Izumi's polynomial equations (p1)-(p9) for C* near-group categories
// with G = Z/n, multiplicity m = n k (Izumi, "A Cuntz algebra approach ...", Thm. irrpe).
//
// The real-linear equations (p1),(p2),(p3),(p6),(p7),(p8),(p9) are solved exactly (Gaussian
// elimination, double precision): b = b0 + N y.  The quadratic equations (p4),(p5) are then
// minimised over y with Levenberg-Marquardt from random starts.  (p10) is evaluated at the end.
//
// Usage: izumi_lm n k alpha eps e_0..e_{k-1} bar_0..bar_{k-1} cidx_0..cidx_{k-1} starts maxit seed
// NUMERICAL EXPLORATION ONLY: a failure to find a solution is not a proof of non-existence.
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <complex>
#include <vector>
#include <random>
#include <algorithm>
using namespace std;
typedef complex<double> C;
static int n, k, alpha_, eps;
static vector<int> e, bar, epst, cidx;
static vector<C> a, c;
static double d, sq;
static C zeta(int m, long j) { return polar(1.0, 2 * M_PI * (double)j / m); }
static C pairf(int g, int h) { return zeta(n, (long)alpha_ * g * h); }
static C chi(int t, int g) { return zeta(n, (long)e[t] * g); }
static inline int IDX(int r, int s, int t, int u) { return ((r * k + s) * k + t) * k + u; }
static int K4;
static vector<int> varOf;  // (x*n+g) -> complex var index or -1
static int V;              // number of complex vars

struct Row { vector<pair<int, double>> cf; double rhs; };

// a real-linear expression in the real coordinates (2 per complex var)
struct Lin { vector<pair<int, C>> lin, conj; C cst; };  // sum lin*b + conj*conj(b) + cst

static void addb(Lin& L, int r, int s, int t, int u, int g, C coef, bool cj) {
  int v = varOf[IDX(r, s, t, u) * n + ((g % n) + n) % n];
  if (v < 0 || abs(coef) == 0) return;
  (cj ? L.conj : L.lin).push_back({v, coef});
}
static void lin2rows(const Lin& L, vector<Row>& rows) {
  // value = sum lin_j (x_j + i y_j) + conj_j (x_j - i y_j) + cst = 0
  Row re, im;
  for (auto& p : L.lin) { re.cf.push_back({2 * p.first, p.second.real()}); re.cf.push_back({2 * p.first + 1, -p.second.imag()});
                          im.cf.push_back({2 * p.first, p.second.imag()}); im.cf.push_back({2 * p.first + 1, p.second.real()}); }
  for (auto& p : L.conj) { re.cf.push_back({2 * p.first, p.second.real()}); re.cf.push_back({2 * p.first + 1, p.second.imag()});
                           im.cf.push_back({2 * p.first, p.second.imag()}); im.cf.push_back({2 * p.first + 1, -p.second.real()}); }
  re.rhs = -L.cst.real(); im.rhs = -L.cst.imag();
  rows.push_back(re); rows.push_back(im);
}

int main(int argc, char** argv) {
  int ai = 1;
  n = atoi(argv[ai++]); k = atoi(argv[ai++]); alpha_ = atoi(argv[ai++]); eps = atoi(argv[ai++]);
  e.resize(k); bar.resize(k); cidx.resize(k); epst.assign(k, 1);
  for (int i = 0; i < k; i++) e[i] = atoi(argv[ai++]);
  for (int i = 0; i < k; i++) bar[i] = atoi(argv[ai++]);
  for (int i = 0; i < k; i++) cidx[i] = atoi(argv[ai++]);
  int starts = atoi(argv[ai++]), maxit = atoi(argv[ai++]); unsigned seed = atoi(argv[ai++]);
  if (eps == -1) for (int t = 0; t < k; t++) if (bar[t] > t) { epst[t] = 1; epst[bar[t]] = -1; }
  int m = n * k; d = (m + sqrt((double)m * m + 4.0 * n)) / 2; sq = sqrt((double)n);
  a.resize(n);
  for (int g = 0; g < n; g++) a[g] = (n % 2 == 0) ? zeta(2 * n, -(long)alpha_ * g * g) : zeta(n, -(long)alpha_ * g * g * ((n + 1) / 2));
  c.resize(k);
  for (int t = 0; t < k; t++) {
    C gm = 0; for (int g = 0; g < n; g++) gm += a[g] * chi(t, g); gm /= sq;
    c[t] = pow(gm, -1.0 / 3.0) * zeta(3, cidx[t]);
  }
  K4 = k * k * k * k;
  varOf.assign(K4 * n, -1); V = 0;
  for (int r = 0; r < k; r++) for (int s = 0; s < k; s++) for (int t = 0; t < k; t++) for (int u = 0; u < k; u++)
    if (((e[r] + e[s] - e[t] - e[u]) % n + n) % n == 0) for (int g = 0; g < n; g++) varOf[IDX(r, s, t, u) * n + g] = V++;
  int R = 2 * V;
  // ---- linear equations
  vector<Row> rows;
  for (int r = 0; r < k; r++) for (int s = 0; s < k; s++) for (int t = 0; t < k; t++) for (int u = 0; u < k; u++)
    for (int g = 0; g < n; g++) {
      { Lin L; for (int h = 0; h < n; h++) addb(L, r, s, t, u, h, pairf(g, h) / sq, false);
        addb(L, s, bar[t], bar[r], u, g, -(double)(eps * epst[r] * epst[t]) * c[u] * a[g] * chi(u, g), false);
        if (!L.lin.empty() || !L.conj.empty()) lin2rows(L, rows); }
      { Lin L; addb(L, r, s, t, u, g, 1.0, true);
        addb(L, t, bar[s], r, bar[u], (n - g) % n, -(double)(epst[s] * epst[u]) * a[g] * chi(u, g), false);
        if (!L.lin.empty() || !L.conj.empty()) lin2rows(L, rows); }
      { Lin L; addb(L, r, s, t, u, g, 1.0, true);
        addb(L, bar[r], u, bar[t], s, (n - g) % n, -(double)(epst[t] * epst[r]) * c[r] * conj(c[t]) * a[g] * chi(r, g), false);
        if (!L.lin.empty() || !L.conj.empty()) lin2rows(L, rows); }
      { Lin L; addb(L, r, s, t, u, g, 1.0, false);
        addb(L, bar[t], bar[u], bar[r], bar[s], g, -(double)(epst[r] * epst[s] * epst[t] * epst[u]) * c[t] * conj(c[r]) * conj(chi(r, g) * chi(s, g)), false);
        if (!L.lin.empty() || !L.conj.empty()) lin2rows(L, rows); }
    }
  for (int s = 0; s < k; s++) for (int u = 0; u < k; u++) {
    Lin L; for (int r = 0; r < k; r++) addb(L, r, s, r, u, 0, 1.0, false); L.cst = (s == u) ? 1.0 / d : 0.0; lin2rows(L, rows);
    Lin M; for (int s2 = 0; s2 < k; s2++) addb(M, s, s2, u, s2, 0, 1.0, false); M.cst = (s == u) ? 1.0 / d : 0.0; lin2rows(M, rows);
  }
  // dense elimination [A | rhs]
  int NR = rows.size();
  vector<vector<double>> A(NR, vector<double>(R + 1, 0.0));
  for (int i = 0; i < NR; i++) { for (auto& p : rows[i].cf) A[i][p.first] += p.second; A[i][R] = rows[i].rhs; }
  vector<int> pivcol; int rk = 0;
  for (int col = 0; col < R && rk < NR; col++) {
    int best = -1; double bv = 1e-9;
    for (int i = rk; i < NR; i++) if (fabs(A[i][col]) > bv) { bv = fabs(A[i][col]); best = i; }
    if (best < 0) continue;
    swap(A[rk], A[best]);
    double pv = A[rk][col]; for (int j = col; j <= R; j++) A[rk][j] /= pv;
    for (int i = 0; i < NR; i++) if (i != rk && fabs(A[i][col]) > 0) { double f = A[i][col]; if (f != 0) for (int j = col; j <= R; j++) A[i][j] -= f * A[rk][j]; }
    pivcol.push_back(col); rk++;
  }
  double incons = 0; for (int i = rk; i < NR; i++) incons = max(incons, fabs(A[i][R]));
  vector<char> isPiv(R, 0); for (int col : pivcol) isPiv[col] = 1;
  vector<int> freec; for (int j = 0; j < R; j++) if (!isPiv[j]) freec.push_back(j);
  int P = freec.size();
  printf("vars(complex)=%d linear_rank=%d free=%d inconsistency=%.3e\n", V, rk, P, incons);
  if (incons > 1e-7) { printf("RESULT linear-inconsistent\n"); return 0; }
  vector<double> z0(R, 0.0); for (int i = 0; i < rk; i++) z0[pivcol[i]] = A[i][R];
  vector<vector<double>> Nm(R, vector<double>(P, 0.0));  // z = z0 + Nm y
  for (int j = 0; j < P; j++) Nm[freec[j]][j] = 1.0;
  for (int i = 0; i < rk; i++) for (int j = 0; j < P; j++) Nm[pivcol[i]][j] = -A[i][freec[j]];
  // ---- quadratic residuals: p4 and p5 entries (complex), restricted to nontrivial ones
  auto Bv = [&](const vector<double>& z, int r, int s, int t, int u, int g) -> C {
    int v = varOf[IDX(r, s, t, u) * n + g]; if (v < 0) return 0.0; return C(z[2 * v], z[2 * v + 1]); };
  struct QR { int type, g, a1, a2, b1, b2; C rhs; };
  vector<QR> qs;
  for (int g = 0; g < n; g++) for (int s = 0; s < k; s++) for (int u = 0; u < k; u++) for (int s2 = 0; s2 < k; s2++) for (int u2 = 0; u2 < k; u2++) {
    if (IDX(s, u, 0, 0) > IDX(s2, u2, 0, 0)) continue;  // hermitian: keep upper triangle
    C rhs = ((s == s2 && u == u2) ? 1.0 / n : 0.0) - ((g == 0 && s == u && s2 == u2) ? 1.0 / d : 0.0);
    qs.push_back({4, g, s, u, s2, u2, rhs});
    rhs = ((s == s2 && u == u2) ? 1.0 / n : 0.0) - ((g == 0 && s == u && s2 == u2) ? 1.0 / d : 0.0);
    qs.push_back({5, g, s, u, s2, u2, rhs});
  }
  int M = 2 * qs.size();
  mt19937 rng(seed); normal_distribution<double> nd(0.0, 1.0);
  double bestR = 1e100;
  vector<double> bestz;
  for (int st = 0; st < starts; st++) {
    vector<double> y(P); for (auto& v : y) v = nd(rng) * 0.3;
    double lam = 1e-2; double Rcur = 0;
    vector<double> z(R);
    auto evalz = [&](const vector<double>& yy, vector<double>& zz) {
      for (int i = 0; i < R; i++) { double s0 = z0[i]; for (int j = 0; j < P; j++) s0 += Nm[i][j] * yy[j]; zz[i] = s0; } };
    auto resid = [&](const vector<double>& zz, vector<double>& res) {
      res.assign(M, 0.0);
      for (size_t q = 0; q < qs.size(); q++) {
        auto& Q = qs[q]; C val = 0;
        if (Q.type == 4) { for (int r = 0; r < k; r++) for (int t = 0; t < k; t++) val += conj(Bv(zz, r, Q.b1, t, Q.b2, Q.g)) * Bv(zz, r, Q.a1, t, Q.a2, Q.g); }
        else { for (int s = 0; s < k; s++) for (int u = 0; u < k; u++) val += Bv(zz, Q.a1, s, Q.a2, u, Q.g) * conj(Bv(zz, Q.b1, s, Q.b2, u, Q.g)); }
        val -= Q.rhs; res[2 * q] = val.real(); res[2 * q + 1] = val.imag();
      }
    };
    vector<double> res, res2, z2(R), y2(P);
    evalz(y, z); resid(z, res); Rcur = 0; for (double v : res) Rcur += v * v;
    for (int it = 0; it < maxit; it++) {
      // Jacobian wrt z (sparse rows) then J_y = J_z * Nm
      vector<double> JtJ((size_t)P * P, 0.0), Jtr(P, 0.0);
      vector<double> rowRe(P), rowIm(P);
      for (size_t q = 0; q < qs.size(); q++) {
        auto& Q = qs[q];
        fill(rowRe.begin(), rowRe.end(), 0.0); fill(rowIm.begin(), rowIm.end(), 0.0);
        auto acc = [&](int v, C dRe, C dIm) {  // d(val)/d(x_v) = dRe, d(val)/d(y_v) = dIm
          const vector<double>& n1 = Nm[2 * v]; const vector<double>& n2 = Nm[2 * v + 1];
          for (int j = 0; j < P; j++) { double a1 = n1[j], a2 = n2[j]; if (a1 == 0 && a2 == 0) continue;
            C dv = dRe * a1 + dIm * a2; rowRe[j] += dv.real(); rowIm[j] += dv.imag(); } };
        if (Q.type == 4) {
          for (int r = 0; r < k; r++) for (int t = 0; t < k; t++) {
            int v1 = varOf[IDX(r, Q.a1, t, Q.a2) * n + Q.g], v2 = varOf[IDX(r, Q.b1, t, Q.b2) * n + Q.g];
            if (v1 < 0 || v2 < 0) continue;
            C B1(z[2 * v1], z[2 * v1 + 1]), B2(z[2 * v2], z[2 * v2 + 1]);
            acc(v1, conj(B2), C(0, 1) * conj(B2)); acc(v2, B1, C(0, -1) * B1);
          }
        } else {
          for (int s = 0; s < k; s++) for (int u = 0; u < k; u++) {
            int v1 = varOf[IDX(Q.a1, s, Q.a2, u) * n + Q.g], v2 = varOf[IDX(Q.b1, s, Q.b2, u) * n + Q.g];
            if (v1 < 0 || v2 < 0) continue;
            C B1(z[2 * v1], z[2 * v1 + 1]), B2(z[2 * v2], z[2 * v2 + 1]);
            acc(v1, conj(B2), C(0, 1) * conj(B2)); acc(v2, B1, C(0, -1) * B1);
          }
        }
        for (int i = 0; i < P; i++) { double ri = rowRe[i], ii = rowIm[i]; if (ri == 0 && ii == 0) continue;
          Jtr[i] += ri * res[2 * q] + ii * res[2 * q + 1];
          double* Jrow = &JtJ[(size_t)i * P];
          for (int j = 0; j < P; j++) Jrow[j] += ri * rowRe[j] + ii * rowIm[j]; }
      }
      bool improved = false;
      for (int tries = 0; tries < 12 && !improved; tries++) {
        vector<double> Am(JtJ); for (int i = 0; i < P; i++) Am[(size_t)i * P + i] += lam * (1.0 + JtJ[(size_t)i * P + i]);
        // Cholesky solve Am dy = -Jtr
        bool ok = true;
        for (int j = 0; j < P && ok; j++) {
          double s0 = Am[(size_t)j * P + j]; for (int kk = 0; kk < j; kk++) s0 -= Am[(size_t)j * P + kk] * Am[(size_t)j * P + kk];
          if (s0 <= 0) { ok = false; break; } double L = sqrt(s0); Am[(size_t)j * P + j] = L;
          for (int i = j + 1; i < P; i++) { double s1 = Am[(size_t)i * P + j]; for (int kk = 0; kk < j; kk++) s1 -= Am[(size_t)i * P + kk] * Am[(size_t)j * P + kk]; Am[(size_t)i * P + j] = s1 / L; }
        }
        if (!ok) { lam *= 10; continue; }
        vector<double> w(P);
        for (int i = 0; i < P; i++) { double s0 = -Jtr[i]; for (int kk = 0; kk < i; kk++) s0 -= Am[(size_t)i * P + kk] * w[kk]; w[i] = s0 / Am[(size_t)i * P + i]; }
        for (int i = P - 1; i >= 0; i--) { double s0 = w[i]; for (int kk = i + 1; kk < P; kk++) s0 -= Am[(size_t)kk * P + i] * w[kk]; w[i] = s0 / Am[(size_t)i * P + i]; }
        for (int i = 0; i < P; i++) y2[i] = y[i] + w[i];
        evalz(y2, z2); resid(z2, res2); double R2 = 0; for (double v : res2) R2 += v * v;
        if (R2 < Rcur) { y = y2; z = z2; res = res2; Rcur = R2; lam = max(lam / 3, 1e-12); improved = true; }
        else lam *= 4;
      }
      if (!improved || Rcur < 1e-26) break;
    }
    printf("start %d  R=%.6e\n", st, sqrt(Rcur)); fflush(stdout);
    if (Rcur < bestR) { bestR = Rcur; bestz = z; }
  }
  // (p10) check at best
  double p10 = 0;
  if (!bestz.empty()) {
    auto B = [&](int r, int s, int t, int u, int g) -> C { return Bv(bestz, r, s, t, u, ((g % n) + n) % n); };
    for (int r = 0; r < k; r++) for (int u = 0; u < k; u++) for (int v = 0; v < k; v++) for (int w = 0; w < k; w++)
      for (int p = 0; p < k; p++) for (int x = 0; x < k; x++) for (int h = 0; h < n; h++) for (int kk = 0; kk < n; kk++) {
        C lhs = 0;
        for (int g = 0; g < n; g++) for (int q = 0; q < k; q++) for (int s = 0; s < k; s++) for (int t = 0; t < k; t++)
          lhs += (double)epst[t] * conj(c[t]) * conj(B(v, w, q, s, g)) * B(bar[r], u, bar[t], s, g + h) * B(p, x, q, t, g + kk);
        lhs *= c[r] * (double)epst[r];
        C rhs = 0; for (int y = 0; y < k; y++) rhs += B(p, y, v, r, kk) * B(x, bar[w], y, bar[u], h);
        rhs *= (double)(epst[u] * epst[w]) * chi(r, h) * conj(chi(u, h) * pairf(h, kk));
        if (r == u && w == bar[v] && x == bar[p]) rhs -= c[u] * (double)(epst[bar[p]] * epst[v]) / (d * sq);
        p10 = max(p10, abs(lhs - rhs));
      }
  }
  printf("RESULT best_R=%.6e p10_max=%.3e\n", sqrt(bestR), p10);
  return 0;
}
