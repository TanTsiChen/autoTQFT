"""kac_peterson: exact-margin WZW modular data from the Kac-Peterson formula.

A DETERMINATION STATION, not a certificate lane: it settles window-attribution questions
(does this affine object's fusion ring carry multiplicity?) with an independent recompute --
S from the Kac-Peterson Weyl sum, N from Verlinde, at 60-digit precision with a 1e-30
integer-rounding margin (30 orders below tolerance; unitarity checked to the same margin).
The emitted fixture is consumed by union_ledger's wall attribution; the ledger never
re-litigates a determination this station made.

Conventions (G2): alpha1 LONG (d1=1), alpha2 SHORT (d2=1/3); Cartan [[2,-1],[-3,2]];
Gram [[2,-1],[-1,2/3]] on the root basis; theta = 2a1+3a2 = Lambda1; h_dual = 4;
level-k integrable weights (m1,m2): 2*m1+m2 <= k; kappa = k + 4.
Identity cross-check against the GH record (twist multiset mod 1, qdims) runs when
GANNONHOEHN_DIR is set; the fixture records both sides.

Scientific dependencies:
  scientific-ref: Kac_Peterson_affine_modular_S@doi_10.1016_0001-8708_84_90032-X
  scientific-ref: Verlinde_fusion_from_modular_S@doi_10.1016_0550-3213_88_90603-7
The Kac--Peterson source fixes the affine modular transformation and the
Verlinde source gives equations (3.11)--(3.13).  The latter paper states the
general RCFT identification conjecturally; this numerical determination
station therefore has no standalone certificate authority.  A future
theorem-level consumer must additionally bind an applicable proof and check
its hypotheses.

Implemented determinations:
  - G2 level 3;
  - the neutral rank-5 factor of A2 level 4 (`GH:5fieldsx`).

Usage: GANNONHOEHN_DIR=/pinned/corpus python3 kac_peterson.py
       emit fixtures/kac_peterson_mult.json and a2_level4_factor_mult.json.
       The writer refuses to stamp source identities without the pinned corpus;
       the pure modular-data functions remain usable without it.
       python3 kac_peterson.py --a2-candidate-only
       writes only the exact A2 factor determination, with its GH id explicitly
       marked candidate until the pinned source cross-check is available.
"""
import argparse
import json
import os
import tempfile
from fractions import Fraction as F

import mpmath as mp

mp.mp.dps = 60
_HERE = os.path.dirname(os.path.abspath(__file__))
TOL = mp.mpf("1e-30")

GRAM = [[F(2), F(-1)], [F(-1), F(2, 3)]]
RHO = (F(3), F(5))                                         # to_roots(1, 1)


def _ip(u, v):
    return sum(GRAM[i][j] * u[i] * v[j] for i in range(2) for j in range(2))


def _to_roots(m1, m2):
    return (F(2 * m1 + m2), F(3 * m1 + 2 * m2))


def _s1(c):
    m = 2 * c[0] - c[1]
    return (c[0] - m, c[1])


def _s2(c):
    m = -3 * c[0] + 2 * c[1]
    return (c[0], c[1] - m)


def _weyl_words():
    """Closure of {s1, s2} acting on a generic probe; G2 gives exactly 12 words."""
    def act(word, c):
        for g in reversed(word):
            c = _s1(c) if g == 1 else _s2(c)
        return c
    probe = (F(1, 7), F(1, 11))
    seen, words, frontier = set(), [], [()]
    while frontier:
        nxt = []
        for w in frontier:
            img = act(w, probe)
            if img not in seen:
                seen.add(img)
                words.append(w)
                nxt += [w + (1,), w + (2,)]
        frontier = nxt
    assert len(words) == 12, len(words)
    return words


def g2_modular_data(k):
    """(weights, twists, S) for affine G2 at level k; S unitary to TOL."""
    kappa = F(k + 4)
    weights = [(a, b) for a in range(k + 1) for b in range(k + 1) if 2 * a + b <= k]
    weights.sort()
    coords = [_to_roots(*m) for m in weights]
    twists = [_ip(c, (c[0] + 2 * RHO[0], c[1] + 2 * RHO[1])) / (2 * kappa) for c in coords]
    words = _weyl_words()

    def act(word, c):
        for g in reversed(word):
            c = _s1(c) if g == 1 else _s2(c)
        return c

    def phase(x):
        return mp.e ** (-2j * mp.pi * mp.mpf(x.numerator) / mp.mpf(x.denominator))

    def stilde(la, mu):
        a = (la[0] + RHO[0], la[1] + RHO[1])
        b = (mu[0] + RHO[0], mu[1] + RHO[1])
        return sum((-1) ** len(w) * phase(_ip(act(w, a), b) / kappa) for w in words)

    n = len(coords)
    St = [[stilde(coords[i], coords[j]) for j in range(n)] for i in range(n)]
    norm = mp.sqrt(sum(abs(St[0][j]) ** 2 for j in range(n)))
    S = [[St[i][j] / norm for j in range(n)] for i in range(n)]
    uerr = max(abs(sum(S[i][x] * mp.conj(S[j][x]) for x in range(n)) - (1 if i == j else 0))
               for i in range(n) for j in range(n))
    assert uerr < TOL, "unitarity failed: %s" % mp.nstr(uerr, 5)
    return weights, twists, S, uerr


def _a2_ip(u, v):
    gram = ((F(2), F(-1)), (F(-1), F(2)))
    return sum(
        gram[i][j] * u[i] * v[j]
        for i in range(2) for j in range(2))


def _a2_to_roots(m1, m2):
    return (F(2 * m1 + m2, 3), F(m1 + 2 * m2, 3))


def _a2_s1(c):
    m = 2 * c[0] - c[1]
    return (c[0] - m, c[1])


def _a2_s2(c):
    m = -c[0] + 2 * c[1]
    return (c[0], c[1] - m)


def _a2_weyl_words():
    def act(word, c):
        for generator in reversed(word):
            c = _a2_s1(c) if generator == 1 else _a2_s2(c)
        return c

    probe = (F(1, 7), F(1, 11))
    seen, words, frontier = set(), [], [()]
    while frontier:
        nxt = []
        for word in frontier:
            image = act(word, probe)
            if image not in seen:
                seen.add(image)
                words.append(word)
                nxt += [word + (1,), word + (2,)]
        frontier = nxt
    assert len(words) == 6, len(words)
    return words


def a2_level4_factor_modular_data():
    """Rank-5 neutral factor of affine A2 level 4, normalized independently."""
    level = 4
    kappa = F(level + 3)
    rho = (F(1), F(1))
    all_weights = [
        (a, b)
        for a in range(level + 1)
        for b in range(level + 1 - a)
    ]
    all_coords = [_a2_to_roots(*weight) for weight in all_weights]
    words = _a2_weyl_words()

    def act(word, c):
        for generator in reversed(word):
            c = _a2_s1(c) if generator == 1 else _a2_s2(c)
        return c

    def phase(x):
        return mp.e ** (
            -2j * mp.pi * mp.mpf(x.numerator) /
            mp.mpf(x.denominator))

    def stilde(la, mu):
        a = (la[0] + rho[0], la[1] + rho[1])
        b = (mu[0] + rho[0], mu[1] + rho[1])
        return sum(
            (-1) ** len(word) *
            phase(_a2_ip(act(word, a), b) / kappa)
            for word in words)

    full_stilde = [
        [stilde(a, b) for b in all_coords]
        for a in all_coords
    ]
    full_norm = mp.sqrt(sum(abs(z) ** 2 for z in full_stilde[0]))
    full_s = [
        [z / full_norm for z in row]
        for row in full_stilde
    ]

    neutral = [
        i for i, (a, b) in enumerate(all_weights)
        if (a + 2 * b) % 3 == 0
    ]
    weights = [all_weights[i] for i in neutral]
    coords = [all_coords[i] for i in neutral]
    restricted = [
        [full_s[i][j] for j in neutral]
        for i in neutral
    ]
    factor_norm = mp.sqrt(sum(abs(z) ** 2 for z in restricted[0]))
    S = [[z / factor_norm for z in row] for row in restricted]
    twists = [
        _a2_ip(
            c, (c[0] + 2 * rho[0], c[1] + 2 * rho[1])) /
        (2 * kappa)
        for c in coords
    ]
    n = len(S)
    uerr = max(
        abs(sum(
            S[i][x] * mp.conj(S[j][x])
            for x in range(n)) - (1 if i == j else 0))
        for i in range(n) for j in range(n))
    assert weights == [(0, 0), (0, 3), (1, 1), (2, 2), (3, 0)]
    assert uerr < TOL, "A2 level-4 factor unitarity failed: %s" % mp.nstr(uerr, 5)
    return weights, twists, S, uerr


def verlinde(S):
    """Integer N from unitary S (unit object = index 0); asserts the 1e-30 margin."""
    n = len(S)
    N, maxdev = {}, mp.mpf(0)
    for a in range(n):
        for b in range(n):
            for c in range(n):
                z = sum(S[a][x] * S[b][x] * mp.conj(S[c][x]) / S[0][x] for x in range(n))
                kk = int(mp.nint(mp.re(z)))
                dev = max(abs(mp.re(z) - kk), abs(mp.im(z)))
                maxdev = max(maxdev, dev)
                assert dev < TOL and kk >= 0, (a, b, c, mp.nstr(z, 5))
                if kk:
                    N[(a, b, c)] = kk
    return N, maxdev


def _gh_crosscheck(twists, S):
    """Identity check vs GH kmG2_3 when the corpus is available; None when it is not."""
    if not os.environ.get("GANNONHOEHN_DIR"):
        return None
    import db_gannonhoehn as GH
    recs, skipped = GH.load_all(GH.corpus_dir())
    if skipped:
        return {
            "status": "GH source projection incomplete",
            "n_skipped_source_files": len(skipped),
        }
    r = recs.get("kmG2_3")
    if not r:
        return {"status": "GH record kmG2_3 absent"}
    ours_h = sorted(str(t % 1) for t in twists)
    theirs_h = sorted(str(F(w) % 1) for w in r["weights"])
    n = len(S)
    ours_qd = sorted(float(mp.re(S[0][j] / S[0][0])) for j in range(n))
    theirs_qd = sorted(r["qdims"]) if r["qdims"] else None
    qd_ok = (
        theirs_qd is not None and len(theirs_qd) == len(ours_qd) and
        max(abs(a - b) for a, b in zip(ours_qd, theirs_qd)) < 1e-9)
    return {"gh_id": "kmG2_3", "twists_mod1_ours": ours_h, "twists_mod1_gh": theirs_h,
            "twists_match": ours_h == theirs_h, "qdims_match": bool(qd_ok)}


def _gh_a2_factor_crosscheck(twists, S):
    if not os.environ.get("GANNONHOEHN_DIR"):
        return None
    import db_gannonhoehn as GH
    recs, skipped = GH.load_all(GH.corpus_dir())
    if skipped:
        return {
            "status": "GH source projection incomplete",
            "n_skipped_source_files": len(skipped),
        }
    record = recs.get("5fieldsx")
    if not record:
        return {"status": "GH record 5fieldsx absent"}
    ours_h = sorted(str(t % 1) for t in twists)
    theirs_h = sorted(str(F(weight) % 1) for weight in record["weights"])
    n = len(S)
    ours_qd = sorted(
        float(mp.re(S[0][j] / S[0][0])) for j in range(n))
    theirs_qd = sorted(record["qdims"]) if record["qdims"] else None
    qd_ok = (
        theirs_qd is not None and len(theirs_qd) == len(ours_qd) and
        max(abs(a - b) for a, b in zip(ours_qd, theirs_qd)) < 1e-9)
    return {
        "gh_id": "5fieldsx",
        "twists_mod1_ours": ours_h,
        "twists_mod1_gh": theirs_h,
        "twists_match": ours_h == theirs_h,
        "qdims_match": bool(qd_ok),
    }


def _source_identity_status(crosscheck):
    if crosscheck is None:
        return "CANDIDATE_PENDING_PINNED_SOURCE_CROSSCHECK"
    if (crosscheck.get("twists_match") is True and
            crosscheck.get("qdims_match") is True):
        return "MATCHED_PINNED_SOURCE"
    return "UNRESOLVED_SOURCE_MISMATCH_OR_INCOMPLETE"


def a2_level4_factor_document():
    weights, twists, S, uerr = a2_level4_factor_modular_data()
    N, maxdev = verlinde(S)
    gh_identity = _gh_a2_factor_crosscheck(twists, S)
    max_fusion_multiplicity = max(N.values())
    multiplicity = sorted(
        [list(wa), list(wb), list(wc), n]
        for (a, b, c), n in N.items() if n > 1
        for wa, wb, wc in [
            (weights[a], weights[b], weights[c])])
    return {
        "schema": "kac-peterson-mult@v1",
        "object": {
            "family": "A2-neutral-factor",
            "level": 4,
            "rank": len(weights),
            "ids": ["GH:5fieldsx"],
            "id_status": _source_identity_status(gh_identity),
        },
        "determination": {
            "max_multiplicity": max_fusion_multiplicity,
            "multiplicity_triples": multiplicity,
            "nonzero_N": len(N),
            "window_attribution": (
                "out-of-window:multiplicity "
                "(D3 release, milestone B)"),
        },
        "checks": {
            "unitarity_maxerr": mp.nstr(uerr, 3),
            "verlinde_int_maxdev": mp.nstr(maxdev, 3),
            "precision_dps": mp.mp.dps,
            "tolerance": "1e-30",
            "gh_identity": gh_identity,
        },
        "twists": [str(t) for t in twists],
        "weights": [list(weight) for weight in weights],
    }


def _write_json_atomic(path, payload):
    fd, tmp = tempfile.mkstemp(
        dir=os.path.dirname(path),
        prefix=".%s." % os.path.basename(path),
        suffix=".tmp")
    try:
        with os.fdopen(fd, "w") as fh:
            json.dump(payload, fh, indent=1, sort_keys=True)
            fh.write("\n")
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except FileNotFoundError:
            pass
        raise


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="recompute exact-margin WZW multiplicity determinations")
    parser.add_argument(
        "--a2-candidate-only",
        action="store_true",
        help=("write only the A2 level-4 neutral-factor determination; "
              "source identity remains candidate unless GH is mounted"))
    args = parser.parse_args(argv)

    if args.a2_candidate_only:
        a2_doc = a2_level4_factor_document()
        status = a2_doc["object"]["id_status"]
        if status == "UNRESOLVED_SOURCE_MISMATCH_OR_INCOMPLETE":
            raise RuntimeError(
                "(A2)_4 factor source identity is %s; refusing fixture write" %
                status)
        a2_out = os.path.join(
            _HERE, "fixtures", "a2_level4_factor_mult.json")
        _write_json_atomic(a2_out, a2_doc)
        print("A2_4 factor candidate: max multiplicity %d "
              "(%d nonzero N; source=%s)"
              % (a2_doc["determination"]["max_multiplicity"],
                 a2_doc["determination"]["nonzero_N"], status))
        print("wrote", a2_out)
        return

    weights, twists, S, uerr = g2_modular_data(3)
    N, maxdev = verlinde(S)
    max_multiplicity = max(N.values())
    mult = sorted([list(a) for a in (wa, wb, wc)] + [n]
                  for (a, b, c), n in N.items() if n > 1
                  for wa, wb, wc in [(weights[a], weights[b], weights[c])])
    gh_identity = _gh_crosscheck(twists, S)
    doc = {
        "schema": "kac-peterson-mult@v1",
        "object": {"family": "G2", "level": 3, "rank": len(weights),
                   "ids": ["GH:kmG2_3", "KAC:(G2)_3"],
                   "id_status": _source_identity_status(gh_identity)},
        "determination": {
            "max_multiplicity": max_multiplicity,
            "multiplicity_triples": mult,
            "nonzero_N": len(N),
            "window_attribution": "out-of-window:multiplicity (D3 release, milestone B)"
                                  if max_multiplicity > 1
                                  else "in-window:multiplicity-free",
        },
        "checks": {"unitarity_maxerr": mp.nstr(uerr, 3),
                   "verlinde_int_maxdev": mp.nstr(maxdev, 3),
                   "precision_dps": mp.mp.dps, "tolerance": "1e-30",
                   "gh_identity": gh_identity},
        "twists": [str(t) for t in twists],
        "weights": [list(w) for w in weights],
    }
    a2_doc = a2_level4_factor_document()
    for name, candidate in (("(G2)_3", doc), ("(A2)_4 factor", a2_doc)):
        status = candidate["object"]["id_status"]
        if status != "MATCHED_PINNED_SOURCE":
            raise RuntimeError(
                "%s source identity is %s; refusing fixture write" %
                (name, status))

    out = os.path.join(_HERE, "fixtures", "kac_peterson_mult.json")
    a2_out = os.path.join(
        _HERE, "fixtures", "a2_level4_factor_mult.json")
    _write_json_atomic(out, doc)
    _write_json_atomic(a2_out, a2_doc)
    print("(G2)_3: max multiplicity %d  (%d nonzero N; unitarity %s; int dev %s)"
          % (max_multiplicity, len(N), doc["checks"]["unitarity_maxerr"],
             doc["checks"]["verlinde_int_maxdev"]))
    print("wrote", out)
    print("A2_4 factor: max multiplicity %d  "
          "(%d nonzero N; unitarity %s; int dev %s)"
          % (a2_doc["determination"]["max_multiplicity"],
             a2_doc["determination"]["nonzero_N"],
             a2_doc["checks"]["unitarity_maxerr"],
             a2_doc["checks"]["verlinde_int_maxdev"]))
    print("wrote", a2_out)


if __name__ == "__main__":
    main()
