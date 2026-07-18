"""Deterministic parser for the AnyonWiki machine-readable corpus (a LOCAL, third-party dev-time
INPUT -- not a dependency, not redistributed with this repo).

AnyonWiki (https://anyonwiki.github.io) publishes, per small multiplicity-free fusion ring, a set
of CSV files under `data/FusionRings/FR_<rank>_<...>/`.  We read them OURSELVES with this exact,
mechanical parser -- never by eye and never by trusting a paraphrase -- so that the downstream
cross-check (`db_crosscheck.py`) is a reproducible PROGRAM.  The corpus is sourced from the
`ANYONWIKI_DIR` environment variable (a local git clone); we commit only our code and our OWN
computed results, never their raw data (same redistribution caution as Kac; ADR 0006 / 0008).

File format (reverse-engineered from the data + the site's Concept pages, then pinned against
known rings -- Ising's 8 sectors, Z_3's two chiralities):

  qdims.csv          one row:  d_1, ..., d_r, FPdim(R)     (FPdim = sum_a d_a^2; d_1 = 1)
  multtab.csv        rows `i, j, k, n` (1-indexed) = fusion coefficient N^k_{ij} = n; zeros omitted
  smat_<t>.csv       r x r unitary symmetric fusion-ring S-matrix; complex entries as `a - b I`
  twistfactors_<t>.csv   n_struct x r; EACH ROW is one modular categorification's spin vector
                     (h_1 = 0 for the unit, then h_a); the topological twist is theta_a = e^{2 pi i h_a}.
                     Block <t> is paired with smat_<t> (one S-matrix, several compatible T's).
  chars.csv          the r characters (common N-eigenvector rows); not needed downstream.

The conformal weights h are EXACT rationals with small denominators; we recover them losslessly by
rational reconstruction (Fraction.limit_denominator) and VALIDATE the reconstruction numerically --
a float that is not a small-denominator rational is flagged, never silently rounded.  The FP-dims
and S-entries are algebraic reals/complex kept as floats (the DB is an untrusted numeric oracle;
exactness enters only through the integer fusion tensor N, which we hand to our own verifier).
"""
import os
import re
import glob
from fractions import Fraction

import sympy


def corpus_dir():
    """The local AnyonWiki clone directory (its top level, containing `data/FusionRings/`), from
    ANYONWIKI_DIR. None if unset/absent -- the corpus is never bundled."""
    d = os.environ.get("ANYONWIKI_DIR")
    if not d:
        return None
    for cand in (d, os.path.join(d, "anyonwiki.github.io")):
        if os.path.isdir(os.path.join(cand, "data", "FusionRings")):
            return cand
    return None


def _read_rows(path):
    """Read a CSV file as a list of stripped, comma-split token lists (skipping blank lines)."""
    with open(path) as fh:
        out = []
        for line in fh:
            line = line.strip()
            if line:
                out.append([tok.strip() for tok in line.split(",")])
        return out


def _parse_complex(tok):
    """Parse one AnyonWiki numeric token into a Python complex.  Forms seen:
    `0`, `-0.707...`, `a - b I`, `a + b I` (Mathematica-style imaginary unit `I`, space-padded)."""
    s = tok.strip()
    if s in ("0", "-0", "0.0"):
        return 0j
    if s.endswith("I"):
        body = s[:-1].strip()                       # drop trailing I
        m = re.match(r"^([-+]?[0-9.eE]+)\s*([-+])\s*([0-9.eE]+)$", body)
        if m:
            re_part = float(m.group(1))
            im_part = float(m.group(3)) * (1.0 if m.group(2) == "+" else -1.0)
            return complex(re_part, im_part)
        m = re.match(r"^([-+])?\s*([0-9.eE]+)$", body)  # pure imaginary `b I` or `- b I`
        if m:
            im = float(m.group(2)) * (-1.0 if m.group(1) == "-" else 1.0)
            return complex(0.0, im)
        raise ValueError("uninterpretable complex token: %r" % tok)
    return complex(float(s), 0.0)


def _rational_reconstruct(x, max_den=100000, tol=1e-9):
    """Recover the exact small-denominator rational h from its float printout (conformal weights
    are always such rationals).  Returns a sympy.Rational.  Raises if the float is NOT within tol
    of a rational with denominator <= max_den -- we never silently round a genuinely non-rational
    value into a fake one."""
    fr = Fraction(x).limit_denominator(max_den)
    if abs(float(fr) - x) > tol:
        raise ValueError("h=%r is not a small-denominator rational (best %s, err %.2e)"
                         % (x, fr, abs(float(fr) - x)))
    return sympy.Rational(fr.numerator, fr.denominator)


def _parse_matrix(path):
    return [[_parse_complex(tok) for tok in row] for row in _read_rows(path)]


def parse_ring(ring_dir):
    """Parse one `FR_*` directory into a structured, exact-where-possible record.  Deterministic."""
    name = os.path.basename(ring_dir.rstrip("/"))

    qd = _read_rows(os.path.join(ring_dir, "qdims.csv"))[0]
    vals = [float(t) for t in qd]
    dims, fpdim = vals[:-1], vals[-1]
    r = len(dims)

    # fusion tensor N^k_{ij} (0-indexed), from the 1-indexed multtab
    N = {}
    for row in _read_rows(os.path.join(ring_dir, "multtab.csv")):
        i, j, k, n = int(row[0]) - 1, int(row[1]) - 1, int(row[2]) - 1, int(row[3])
        N[(i, j, k)] = n
    max_label = max(max(t[:3]) for t in N) + 1
    if max_label != r:
        raise ValueError("%s: multtab rank %d != qdims rank %d" % (name, max_label, r))

    # dual involution a* : the unique b with N^{unit}_{a,b} = 1 (Frobenius reciprocity, unit = 0)
    dual = []
    for a in range(r):
        stars = [b for b in range(r) if N.get((a, b, 0), 0) == 1]
        if len(stars) != 1:
            raise ValueError("%s: object %d has %d duals (expected 1)" % (name, a, len(stars)))
        dual.append(stars[0])

    # modular data: paired (S-matrix, twist-block) sets, indexed by <t>
    smatrices, twist_blocks = [], []
    for spath in sorted(glob.glob(os.path.join(ring_dir, "smat_*.csv"))):
        t = re.search(r"smat_(\d+)\.csv$", spath).group(1)
        tpath = os.path.join(ring_dir, "twistfactors_%s.csv" % t)
        S = _parse_matrix(spath)
        block = [[_rational_reconstruct(float(tok)) for tok in row] for row in _read_rows(tpath)] \
            if os.path.exists(tpath) else []
        smatrices.append(S)
        twist_blocks.append(block)

    return {
        "id": name, "rank": r, "dims": dims, "fpdim": fpdim,
        "N": N, "dual": dual,
        "smatrices": smatrices, "twist_blocks": twist_blocks,
        "has_modular_data": bool(smatrices),
    }


def to_based_ring_spec(record):
    """Our verifier's fusion-ring input schema (verify_based_ring / fusion_rings) from a record.
    Labels are '1','2',... with '1' the unit; the integer fusion tensor is carried EXACTLY."""
    labels = [str(a + 1) for a in range(record["rank"])]
    coeffs = [{"a": str(i + 1), "b": str(j + 1), "c": str(k + 1), "n": n}
              for (i, j, k), n in sorted(record["N"].items()) if n]
    return {
        "schema_version": "BasedRingPresentationSpec@v1-draft",
        "convention_version": "autotqft-based-ring-conventions@v0-draft",
        "basis_labels": labels,
        "unit_label": "1",
        "dual": {str(a + 1): str(b + 1) for a, b in enumerate(record["dual"])},
        "fusion_coefficients": coeffs,
    }


def iter_corpus(root=None):
    """Yield parsed records for every fusion ring in the corpus, in sorted (rank, index) order.
    Rings that fail to parse yield an {'id','error'} record instead of raising -- the caller
    reports them; nothing is skipped silently."""
    root = root or corpus_dir()
    if not root:
        return
    frdir = os.path.join(root, "data", "FusionRings")

    def sort_key(p):
        m = re.match(r"FR_(\d+)_(\d+)_(\d+)_(\d+)", os.path.basename(p))
        return tuple(int(g) for g in m.groups()) if m else (999,)

    for d in sorted(glob.glob(os.path.join(frdir, "FR_*")), key=sort_key):
        if not os.path.isdir(d):
            continue
        try:
            yield parse_ring(d)
        except Exception as exc:                                    # noqa: BLE001
            yield {"id": os.path.basename(d), "error": "%s: %s" % (type(exc).__name__, exc)}


if __name__ == "__main__":
    root = corpus_dir()
    if not root:
        print("ANYONWIKI_DIR is not set (or has no data/FusionRings). The corpus is a LOCAL,")
        print("third-party input and is not bundled. Point ANYONWIKI_DIR at a local clone of")
        print("https://github.com/anyonwiki/anyonwiki.github.io to use this parser.")
        raise SystemExit(0)

    by_rank, n_mod, n_struct, errors = {}, 0, 0, []
    for rec in iter_corpus(root):
        if "error" in rec:
            errors.append(rec)
            continue
        by_rank.setdefault(rec["rank"], [0, 0])
        by_rank[rec["rank"]][0] += 1
        if rec["has_modular_data"]:
            by_rank[rec["rank"]][1] += 1
            n_mod += 1
            n_struct += sum(len(b) for b in rec["twist_blocks"])
    total = sum(v[0] for v in by_rank.values())
    print("AnyonWiki corpus at %s" % root)
    print("  rank : #rings (#with modular data)")
    for rk in sorted(by_rank):
        print("  %4d : %d (%d)" % (rk, by_rank[rk][0], by_rank[rk][1]))
    print("  total: %d rings, %d with modular data, %d modular structures (twist rows)"
          % (total, n_mod, n_struct))
    if errors:
        print("  PARSE ERRORS (%d):" % len(errors))
        for e in errors[:20]:
            print("    %-16s %s" % (e["id"], e["error"]))
