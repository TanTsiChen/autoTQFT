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
  twistfactors_<t>.csv   n_struct x r; EACH ROW is a fusion-ring-associated candidate spin vector
                     (h_1 = 0 for the unit, then h_a); the topological twist is theta_a = e^{2 pi i h_a}.
                     Block <t> is paired with smat_<t> (one S-matrix, several compatible T's).
                     These S/T rows do not by themselves assert that a realizing modular category
                     exists; that requires separate category-level evidence.
  chars.csv          numeric irreducible-character rows of the fusion algebra;
                     for a noncommutative based ring their count need not equal
                     the rank, so they must not be treated as r common
                     N-eigenvectors; not yet used downstream.

The conformal weights h are finite decimal source tokens.  A bounded rational-reconstruction window
may propose a unique small-denominator rational compatible with each token, but the token alone does
not prove that the external source intended that exact rational.  We therefore preserve every raw
row, label admitted rationals as candidates, and record a row-local recognition error instead of
dropping the ring when no candidate is admitted.  In ``twist_blocks``, each raw source row occupies
the same position and is either a candidate list or ``None``.  The FP-dims and S-entries are likewise
numeric.  Exactness enters authoritatively only through the integer fusion tensor N and through exact
candidate tables subsequently checked by our verifier; external-source identity remains a separately
graded provenance claim.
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


def _rational_candidate(token, max_den=100000, tol="1e-12"):
    """Propose one bounded-denominator rational compatible with a source token.

    The token is parsed lexically as a rational, avoiding the extra information
    loss of an intermediate binary float.  The residual gate is tightened, when
    necessary, below one quarter of the minimum spacing between distinct
    rationals with denominators at most ``max_den``.  Thus at most one candidate
    can clear the declared window.  This proves uniqueness *within the proposal
    window*, not equality to the unknown exact value that produced the external
    finite decimal.
    """
    observed = Fraction(str(token))
    fr = observed.limit_denominator(max_den)
    configured_gate = Fraction(str(tol))
    uniqueness_gate = Fraction(1, 4 * max_den * max_den)
    gate = min(configured_gate, uniqueness_gate)
    err = abs(fr - observed)
    if err > gate:
        raise ValueError(
            "h token %r has no admitted rational candidate "
            "(denominator <= %d, best %s, residual %.3e, gate %.3e)"
            % (token, max_den, fr, float(err), float(gate)))
    return sympy.Rational(fr.numerator, fr.denominator)


def _candidate_block(raw_block, block_index, rank, max_den=100000, tol="1e-12"):
    """Recognize one twist block without changing its source-row cardinality.

    A failed row is represented by ``None`` and a structured error.  This keeps
    source enumeration complete while preventing a failed numerical proposal
    from masquerading as either an exact value or an absent external object.
    """
    candidates, errors = [], []
    for row_index, row in enumerate(raw_block, 1):
        try:
            if len(row) != rank:
                raise ValueError(
                    "twist row has %d tokens, expected ring rank %d"
                    % (len(row), rank))
            candidate = [
                _rational_candidate(tok, max_den=max_den, tol=tol)
                for tok in row
            ]
        except (ValueError, ZeroDivisionError) as exc:
            candidate = None
            errors.append({
                "block": int(block_index),
                "row": row_index,
                "source_h_tokens": list(row),
                "error": "%s: %s" % (type(exc).__name__, exc),
            })
        candidates.append(candidate)
    return candidates, errors


def _parse_matrix(path):
    return [[_parse_complex(tok) for tok in row] for row in _read_rows(path)]


def parse_ring(ring_dir):
    """Parse one `FR_*` directory into a structured, exact-where-possible record.  Deterministic."""
    name = os.path.basename(ring_dir.rstrip("/"))

    qd_rows = _read_rows(os.path.join(ring_dir, "qdims.csv"))
    if len(qd_rows) != 1 or len(qd_rows[0]) < 2:
        raise ValueError(
            "%s: qdims.csv must contain exactly one nonempty row with "
            "at least one object dimension and FPdim" % name)
    qd = qd_rows[0]
    vals = [float(t) for t in qd]
    dims, fpdim = vals[:-1], vals[-1]
    r = len(dims)

    # fusion tensor N^k_{ij} (0-indexed), from the 1-indexed multtab
    N = {}
    for row_index, row in enumerate(
            _read_rows(os.path.join(ring_dir, "multtab.csv")), 1):
        if len(row) != 4:
            raise ValueError(
                "%s: multtab row %d has %d tokens, expected 4"
                % (name, row_index, len(row)))
        i, j, k, n = (
            int(row[0]) - 1, int(row[1]) - 1,
            int(row[2]) - 1, int(row[3]))
        if not (0 <= i < r and 0 <= j < r and 0 <= k < r):
            raise ValueError(
                "%s: multtab row %d has label outside 1..%d"
                % (name, row_index, r))
        if n <= 0:
            raise ValueError(
                "%s: multtab row %d has nonpositive multiplicity %d"
                % (name, row_index, n))
        key = (i, j, k)
        if key in N:
            raise ValueError(
                "%s: duplicate multtab coefficient at row %d for %s"
                % (name, row_index, key))
        N[key] = n
    if not N:
        raise ValueError("%s: multtab.csv has no nonzero coefficients" % name)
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
    smatrices, smatrix_token_blocks = [], []
    twist_blocks, twist_token_blocks, modular_block_ids = [], [], []
    twist_candidate_errors = []
    smat_paths = sorted(glob.glob(os.path.join(ring_dir, "smat_*.csv")))
    twist_paths = sorted(glob.glob(os.path.join(ring_dir, "twistfactors_*.csv")))
    smat_by_id = {
        int(re.search(r"smat_(\d+)\.csv$", path).group(1)): path
        for path in smat_paths
    }
    twist_by_id = {
        int(re.search(r"twistfactors_(\d+)\.csv$", path).group(1)): path
        for path in twist_paths
    }
    if set(smat_by_id) != set(twist_by_id):
        raise ValueError(
            "%s: S/twist block ids differ (S=%s, twist=%s)"
            % (name, sorted(smat_by_id), sorted(twist_by_id)))
    for block_id in sorted(smat_by_id):
        spath = smat_by_id[block_id]
        t = str(block_id)
        tpath = os.path.join(ring_dir, "twistfactors_%s.csv" % t)
        raw_s = _read_rows(spath)
        if len(raw_s) != r or any(len(row) != r for row in raw_s):
            raise ValueError(
                "%s/s%d: S matrix shape %s, expected %dx%d"
                % (name, block_id, [len(row) for row in raw_s], r, r))
        S = [[_parse_complex(tok) for tok in row] for row in raw_s]
        raw_block = _read_rows(tpath)
        block, errors = _candidate_block(raw_block, block_id, r)
        smatrices.append(S)
        smatrix_token_blocks.append(raw_s)
        twist_blocks.append(block)
        twist_token_blocks.append(raw_block)
        modular_block_ids.append(block_id)
        twist_candidate_errors.extend(errors)

    n_twist_rows = sum(len(block) for block in twist_token_blocks)
    n_twist_candidates = sum(
        row is not None for block in twist_blocks for row in block)

    return {
        "id": name, "rank": r, "dims": dims, "fpdim": fpdim,
        "qdim_tokens": qd[:-1], "fpdim_token": qd[-1],
        "N": N, "dual": dual,
        "smatrices": smatrices,
        "smatrix_token_blocks": smatrix_token_blocks,
        "modular_block_ids": modular_block_ids,
        "twist_blocks": twist_blocks,
        "twist_token_blocks": twist_token_blocks,
        "twist_candidate_errors": twist_candidate_errors,
        "n_twist_rows": n_twist_rows,
        "n_twist_candidates": n_twist_candidates,
        "twist_candidate_policy": {
            "kind": "unique-bounded-rational-candidate",
            "max_denominator": 100000,
            "configured_residual_gate": "1e-12",
            "uniqueness_gate": "1/(4*max_denominator^2)",
            "external_source_identity": "UNPROVED",
        },
        "has_modular_data": bool(smatrices),
    }


def to_based_ring_spec(record):
    """Our verifier's fusion-ring input schema (verify_based_ring / fusion_rings) from a record.
    Labels are '1','2',... with '1' the unit; the integer fusion tensor is carried EXACTLY."""
    labels = [str(a + 1) for a in range(record["rank"])]
    coeffs = [{"a": str(i + 1), "b": str(j + 1), "c": str(k + 1), "n": n}
              for (i, j, k), n in sorted(record["N"].items()) if n]
    return {
        "schema_version": "BasedRingPresentationSpec@v1",
        "convention_version": "autotqft-basedring-conventions@v0-draft",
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
        raise SystemExit(2)

    by_rank, n_mod, n_rows, n_candidates, errors = {}, 0, 0, 0, []
    for rec in iter_corpus(root):
        if "error" in rec:
            errors.append(rec)
            continue
        by_rank.setdefault(rec["rank"], [0, 0])
        by_rank[rec["rank"]][0] += 1
        if rec["has_modular_data"]:
            by_rank[rec["rank"]][1] += 1
            n_mod += 1
            n_rows += rec["n_twist_rows"]
            n_candidates += rec["n_twist_candidates"]
    total = sum(v[0] for v in by_rank.values())
    print("AnyonWiki corpus at %s" % root)
    print("  rank : #rings (#with modular data)")
    for rk in sorted(by_rank):
        print("  %4d : %d (%d)" % (rk, by_rank[rk][0], by_rank[rk][1]))
    print("  total: %d rings, %d with modular data, %d source twist rows, "
          "%d admitted rational candidates"
          % (total, n_mod, n_rows, n_candidates))
    print("  unadmitted twist rows: %d" % (n_rows - n_candidates))
    if errors:
        print("  PARSE ERRORS (%d):" % len(errors))
        for e in errors[:20]:
            print("    %-16s %s" % (e["id"], e["error"]))
    raise SystemExit(0 if total > 0 and not errors else 1)
