#!/usr/bin/env python3
"""Driver: integral programme for one pair (N, k) over a list of candidate centres Z(K).
Writes JSON lines to frontier_data/integral_<N>_<k>.jsonl.  Exploratory, NOT machine-checked."""
import sys, json, time
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import integral_program as ip


def run_pair(N, k, cands, n, out, want=20, ansatz=False):
    for label, ZK in cands:
        for eps in [1, -1]:
            for nu2 in [1, -1]:
                t0 = time.time()
                rec = {"N": N, "k": k, "K": label, "n": n, "eps": eps, "nu2": nu2, "ansatz": ansatz}
                try:
                    res = ip.csearch(N, k, ZK, n, eps, nu2, want=want, ansatz=ansatz, timeout=1500)
                except Exception as ex:
                    rec["status"] = "error " + repr(ex)[:200]
                    print(json.dumps(rec), flush=True); out.write(json.dumps(rec) + "\n"); out.flush()
                    continue
                rec["m_status"] = res[0]
                if res[0] != "feasible":
                    rec["reason"] = str(res[1])[:300]
                    rec["status"] = res[0]
                else:
                    P = res[3]
                    rec["status"] = "m-feasible, structure/Verlinde fails"
                    for lam, m in res[1]:
                        good, info = ip.structure_search(P, m)
                        if good:
                            c, pure, sgn, hom, per = good[0]
                            S = ip.explicit_from_structure(P, m, per)
                            chk = ip.check_explicit(P, S)
                            rec["status"] = "FEASIBLE"
                            rec["m"] = {str(e): int(v) for e, v in enumerate(m) if v}
                            rec["types"] = {f"{a},{b}": cnt for (a, b), cnt in c.items()}
                            rec["pure_mass"] = pure
                            rec["V_sign"] = sgn
                            rec["Hom1Vm"] = hom
                            rec["recheck"] = {kk: (vv if kk != 'verlinde_V' else str(vv)) for kk, vv in chk.items()}
                            rec["structure"] = {str(e): [list(t) for t in o] for e, o in per.items()}
                            break
                rec["secs"] = round(time.time() - t0, 1)
                short = {kk: rec[kk] for kk in rec if kk not in ("m", "structure", "recheck")}
                print(json.dumps(short), flush=True)
                out.write(json.dumps(rec) + "\n"); out.flush()
