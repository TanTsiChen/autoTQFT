"""Mechanical cross-checks of the AnyonWiki corpus -- a reproducible PROGRAM, never an LLM eyeballing
numbers.  Builds edges of a corroboration graph whose nodes are independent sources (the DB, our
exact verifier, and -- elsewhere -- Kac).  Nothing here is a verification dependency (ADR 0006):
the DB is an untrusted numeric oracle; exactness enters only through the integer fusion tensor N,
which we hand to our own verifier.

Independence of the edges is NOT equal, and a "consensus" is only as strong as its weakest edge:
  our verifier <-> anything   strongest (exact, from-scratch, independent stack)
  Kac <-> DB                  strong    (Kac computes from affine-Lie-algebra data)
  DB <-> DB                   weakest   (classification DBs may share literature provenance)
So the corpus this produces is a cross-validated REGRESSION ORACLE with per-entry provenance, not a
"verified" DB.  Verification happens only when our verifier reproduces the data exactly (E2/E4).

Two layers here:
  selfcheck(record)        internal, per-entry mechanical consistency of ONE DB entry, including
                           the DB<->our-verifier edge (feed the exact N to verify_based_ring).
  (DB<->DB and DB<->Kac cross-checks build on parse + these primitives; added as those sources
   are wired -- Gannon-Hohn scraping / kac_reference.json.)

All modular-data checks are numeric with an explicit absolute tolerance (no implicit
relative tolerance; the DB prints ~16-digit floats). Nonfinite arithmetic never passes;
the fusion-ring axioms are checked EXACTLY by our verifier on the integer tensor.
"""
import cmath
import math

import numpy as np

import db_anyonwiki as AW
from autotqft.verification import based_ring as BR

TOL = 1e-9


def _smatrix(record, t):
    return np.array(record["smatrices"][t], dtype=complex)


def _fusion_matrices(record):
    """The fusion matrices (N_i)^k_j = N^k_{i j} as numpy arrays, one per object i."""
    r = record["rank"]
    mats = [np.zeros((r, r)) for _ in range(r)]
    for (i, j, k), n in record["N"].items():
        mats[i][k, j] = n
    return mats


def _check(results, name, ok, detail=""):
    results.append({"check": name, "ok": bool(ok), "detail": detail})
    return ok


def selfcheck(record):
    """Per-entry mechanical consistency.  Returns {'id', 'checks':[...], 'ok':bool, 'c_by_struct':[...]}.
    Covers: FP-dim homomorphism, our-verifier based-ring verdict (exact), and for every modular
    structure: S symmetric/unitary, S^2 = charge conjugation, S_{1i}=d_i/sqrt(FPdim), the Verlinde
    formula reproducing N, and two independent central charges (Gauss sum vs the (ST)^3 relation)."""
    res = []
    r = record["rank"]
    dims = np.array(record["dims"], dtype=float)
    fpdim = record["fpdim"]

    # --- fusion-ring level (exact where it counts) ---
    _check(res, "fpdim=sum d^2", abs(fpdim - float(np.sum(dims ** 2))) < 1e-6)
    _check(res, "d_1=1", abs(dims[0] - 1.0) < 1e-6)
    # FP-dim is the Perron homomorphism: d_i d_j = sum_k N^k_{ij} d_k
    Nmats = _fusion_matrices(record)
    fp_ok = all(abs(dims[i] * dims[j] - sum(record["N"].get((i, j, k), 0) * dims[k]
                                            for k in range(r))) < 1e-6
                for i in range(r) for j in range(r))
    _check(res, "FP-dim homomorphism", fp_ok)

    # DB <-> our verifier: the integer tensor must be an EXACT valid based ring
    br = BR.check(AW.to_based_ring_spec(record))
    _check(res, "our verify_based_ring", br["outcome"] == BR.PROVED, br["outcome"])

    # --- modular data level (numeric, per structure) ---
    c_by_struct = []
    for t, S in enumerate(record["smatrices"]):
        S = np.array(S, dtype=complex)
        tag = "S[%d]" % t
        finite = bool(np.all(np.isfinite(S)))
        _check(res, tag + " symmetric", finite and np.allclose(S, S.T, rtol=0, atol=TOL))
        _check(res, tag + " unitary", np.allclose(S.conj().T @ S, np.eye(r), rtol=0, atol=1e-7))
        # S^2 = charge conjugation permutation C_{ij} = delta_{j, i*} = N^1_{ij}
        C = np.array([[record["N"].get((i, j, 0), 0) for j in range(r)] for i in range(r)], dtype=float)
        _check(res, tag + " S^2=C", np.allclose(S @ S, C, rtol=0, atol=1e-7))
        # first row / column fixes the normalization: S_{1i} = d_i / sqrt(FPdim)
        _check(res, tag + " S_1i=d_i/D", np.allclose(S[0, :].real, dims / math.sqrt(fpdim), rtol=0, atol=1e-6)
               and np.allclose(S[0, :].imag, 0, rtol=0, atol=1e-6))
        # Verlinde: N^k_{ij} = sum_a S_ia S_ja conj(S_ka) / S_1a  -- S reproduces the DB's own fusion
        S1 = S[0, :]
        verl_ok = finite and bool(np.all(S1 != 0))
        if verl_ok:
            for i in range(r):
                for j in range(r):
                    with np.errstate(over="ignore", invalid="ignore", divide="ignore"):
                        col = np.sum(S[i, :] * S[j, :] * S.conj() / S1, axis=1)
                    if not np.all(np.isfinite(col)):
                        verl_ok = False
                    for k in range(r):
                        if abs(col[k].real - record["N"].get((i, j, k), 0)) > 1e-6 or abs(col[k].imag) > 1e-6:
                            verl_ok = False
        _check(res, tag + " Verlinde reproduces N", verl_ok)

        # central charge from each compatible twist row, two independent ways
        for row in record["twist_blocks"][t] if t < len(record["twist_blocks"]) else []:
            if row is None:
                continue
            theta = np.array([cmath.exp(2j * math.pi * float(h)) for h in row])
            # (a) Gauss sum anomaly: p_+ = sum d_a^2 theta_a ; |p_+| = D ; arg -> c mod 8
            p_plus = np.sum(dims ** 2 * theta)
            gauss_D_ok = abs(abs(p_plus) - math.sqrt(fpdim)) < 1e-6
            c_gauss = (cmath.phase(p_plus) * 8 / (2 * math.pi)) % 8
            # (b) with the TOPOLOGICAL T=diag(theta) (no -c/24 shift), (ST)^3 = e^{2 pi i c/8} S^2
            # (the CFT c/24 in eta is absorbed into topological theta); scalar phase = pi c/4 -> c mod 8
            T = np.diag(theta)
            ST3 = np.linalg.matrix_power(S @ T, 3)
            S2 = S @ S
            scal = ST3[np.abs(S2) > 1e-6] / S2[np.abs(S2) > 1e-6]
            st3_scalar_ok = scal.size > 0 and np.all(np.isfinite(scal)) and np.allclose(scal, scal[0], rtol=0, atol=1e-6)
            c_st3 = (cmath.phase(scal[0]) * 8 / (2 * math.pi)) % 8 if st3_scalar_ok else None
            c_consistent = c_st3 is not None and (abs((c_gauss - c_st3) % 8) < 1e-4
                                                  or abs((c_gauss - c_st3) % 8 - 8) < 1e-4)
            _check(res, tag + " Gauss |p+|=D", gauss_D_ok)
            _check(res, tag + " (ST)^3 scalar*S^2", st3_scalar_ok)
            _check(res, tag + " c(Gauss)=c((ST)^3) mod 8", c_consistent,
                   "c=%.4f vs %s" % (c_gauss, ("%.4f" % c_st3) if c_st3 is not None else "n/a"))
            c_by_struct.append({"twists_h": [str(h) for h in row], "c_mod8": round(c_gauss, 6)})

    ok = all(c["ok"] for c in res)
    return {
        "id": record["id"],
        "rank": r,
        "checks": res,
        "ok": ok,
        "c_by_struct": c_by_struct,
        "twist_source_rows": record.get("n_twist_rows", 0),
        "twist_candidates_admitted": record.get("n_twist_candidates", 0),
        "twist_candidate_errors": record.get("twist_candidate_errors", []),
    }


def run_corpus(root=None):
    """Mechanical self-check over the whole corpus; returns a machine report (no LLM in the loop)."""
    reports, parse_errors, check_errors = [], [], []
    n_source_records = 0
    for rec in AW.iter_corpus(root):
        n_source_records += 1
        if "error" in rec:
            parse_errors.append(rec)
            continue
        try:
            reports.append(selfcheck(rec))
        except Exception as exc:                            # noqa: BLE001
            check_errors.append({
                "id": rec.get("id"),
                "error": "%s: %s" % (type(exc).__name__, exc),
            })
    source_projection_complete = (
        n_source_records > 0 and not parse_errors and not check_errors)
    return {
        "schema": "anyonwiki-selfcheck@v2",
        "source_records": n_source_records,
        "reports": reports,
        "parse_errors": parse_errors,
        "check_errors": check_errors,
        "source_projection_complete": source_projection_complete,
        "scientific_pass": (
            source_projection_complete and
            all(report["ok"] for report in reports)),
    }


if __name__ == "__main__":
    root = AW.corpus_dir()
    if not root:
        print("ANYONWIKI_DIR not set; the corpus is a local, un-bundled third-party input.")
        raise SystemExit(2)

    rep = run_corpus(root)
    reports = rep["reports"]
    parse_errors = rep["parse_errors"]
    check_errors = rep["check_errors"]
    n = len(reports)
    n_ok = sum(1 for r in reports if r["ok"])
    n_mod = sum(1 for r in reports if r["c_by_struct"])

    # aggregate failures by check name (mechanical -- point us straight at any convention gap / DB error)
    import re
    fails = {}
    for r in reports:
        for c in r["checks"]:
            if not c["ok"]:
                fails.setdefault(re.sub(r"\[\d+\]", "", c["check"]), []).append(r["id"])
    print("AnyonWiki mechanical self-check: %d rings parsed, %d fully consistent, %d with modular data"
          % (n, n_ok, n_mod))
    if parse_errors:
        print("  parse errors: %d" % len(parse_errors))
    if check_errors:
        print("  self-check execution errors: %d" % len(check_errors))
    if fails:
        print("  FAILING CHECKS (check -> #rings):")
        for name, ids in sorted(fails.items(), key=lambda kv: -len(kv[1])):
            print("    %-32s %3d   e.g. %s" % (name, len(ids), ", ".join(ids[:5])))
    elif not parse_errors and not check_errors:
        print("  ALL mechanical checks pass across the corpus.")
    else:
        print("  CORPUS CHECK INCOMPLETE: source errors prevent a full claim.")
    # show the based-ring (DB<->verifier) edge explicitly -- the strongest edge we have locally
    br_fail = [r["id"] for r in reports
               if any(c["check"] == "our verify_based_ring" and not c["ok"] for c in r["checks"])]
    print("  DB<->our-verifier (exact based-ring) : %d/%d PROVED%s"
          % (n - len(br_fail), n, ("  FAILS: " + ", ".join(br_fail[:10])) if br_fail else ""))
    raise SystemExit(0 if rep["scientific_pass"] else 1)
