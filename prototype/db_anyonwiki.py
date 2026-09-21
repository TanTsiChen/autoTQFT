"""Deterministic parser for the AnyonWiki machine-readable corpus (a LOCAL, third-party dev-time
INPUT -- not a dependency, not redistributed with this repo).

AnyonWiki (https://anyonwiki.github.io) publishes, per small multiplicity-free fusion ring, a set
of CSV files under `data/FusionRings/FR_<rank>_<...>/`.  We read them OURSELVES with this exact,
mechanical parser -- never by eye and never by trusting a paraphrase -- so that the downstream
cross-check (`db_numeric_categories.run_corpus`) is a reproducible PROGRAM.  The corpus is sourced from the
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


def parse_fusion_coefficients(rows, rank, name):
    """Read complete sparse integer N (zero-indexed), without testing categorifiability."""
    if type(rank) is not int or rank < 1:
        raise ValueError("%s: fusion rank must be a positive integer" % name)
    coefficients = {}
    for row_index, row in enumerate(rows, 1):
        if len(row) != 4:
            raise ValueError("%s: multtab row %d has %d tokens, expected 4"
                             % (name, row_index, len(row)))
        i, j, k, n = (int(token) for token in row)
        if not (1 <= min(i, j, k) <= max(i, j, k) <= rank) or n <= 0:
            raise ValueError("%s: multtab row %d has an out-of-rank label or nonpositive multiplicity"
                             % (name, row_index))
        key = (i - 1, j - 1, k - 1)
        if key in coefficients:
            raise ValueError("%s: duplicate multtab coefficient at row %d for %s"
                             % (name, row_index, key))
        coefficients[key] = n
    if not coefficients:
        raise ValueError("%s: multtab.csv has no nonzero coefficients" % name)
    if {a for key in coefficients for a in key} != set(range(rank)):
        raise ValueError("%s: multtab does not expose every declared label" % name)
    return coefficients


def parse_ring(ring_dir, *, source_only=False):
    """Read exact N and raw tokens; numeric candidates are a separate, optional stage.

    Source-only intake neither converts decimal tokens nor constructs duals or
    rational candidates. Its output asserts no mathematical validity. The default
    numeric reader retains its complete prior output and rejection checks.
    """
    name = os.path.basename(ring_dir.rstrip("/"))
    qd_rows = _read_rows(os.path.join(ring_dir, "qdims.csv"))
    if len(qd_rows) != 1 or len(qd_rows[0]) < 2:
        raise ValueError(
            "%s: qdims.csv must contain exactly one nonempty row with "
            "at least one object dimension and FPdim" % name)
    qd = qd_rows[0]
    r = len(qd) - 1
    N = parse_fusion_coefficients(
        _read_rows(os.path.join(ring_dir, "multtab.csv")), r, name)

    smat_by_id = {
        int(re.search(r"smat_(\d+)\.csv$", path).group(1)): path
        for path in sorted(glob.glob(os.path.join(ring_dir, "smat_*.csv")))}
    twist_by_id = {
        int(re.search(r"twistfactors_(\d+)\.csv$", path).group(1)): path
        for path in sorted(glob.glob(os.path.join(ring_dir, "twistfactors_*.csv")))}
    if set(smat_by_id) != set(twist_by_id):
        raise ValueError("%s: S/twist block ids differ (S=%s, twist=%s)"
                         % (name, sorted(smat_by_id), sorted(twist_by_id)))
    smatrix_token_blocks, twist_token_blocks = [], []
    modular_block_ids = sorted(smat_by_id)
    for block_id in modular_block_ids:
        raw_s = _read_rows(smat_by_id[block_id])
        if len(raw_s) != r or any(len(row) != r for row in raw_s):
            raise ValueError("%s/s%d: S matrix shape %s, expected %dx%d"
                             % (name, block_id, [len(row) for row in raw_s], r, r))
        smatrix_token_blocks.append(raw_s)
        twist_token_blocks.append(_read_rows(twist_by_id[block_id]))
    record = {
        "id": name, "rank": r, "qdim_tokens": qd[:-1], "fpdim_token": qd[-1],
        "N": N, "smatrix_token_blocks": smatrix_token_blocks,
        "modular_block_ids": modular_block_ids, "twist_token_blocks": twist_token_blocks,
        "n_twist_rows": sum(len(block) for block in twist_token_blocks),
        "has_modular_data": bool(smatrix_token_blocks),
    }
    if source_only:
        return record

    vals = [float(token) for token in qd]
    dual = []
    for a in range(r):
        stars = [b for b in range(r) if N.get((a, b, 0), 0) == 1]
        if len(stars) != 1:
            raise ValueError("%s: object %d has %d duals (expected 1)" % (name, a, len(stars)))
        dual.append(stars[0])
    smatrices = [
        [[_parse_complex(token) for token in row] for row in block]
        for block in smatrix_token_blocks]
    twist_blocks, twist_candidate_errors = [], []
    for block_id, raw_block in zip(modular_block_ids, twist_token_blocks):
        candidates, errors = _candidate_block(raw_block, block_id, r)
        twist_blocks.append(candidates)
        twist_candidate_errors.extend(errors)
    record.update({
        "dims": vals[:-1], "fpdim": vals[-1], "dual": dual, "smatrices": smatrices,
        "twist_blocks": twist_blocks, "twist_candidate_errors": twist_candidate_errors,
        "n_twist_candidates": sum(row is not None for block in twist_blocks for row in block),
        "twist_candidate_policy": {
            "kind": "unique-bounded-rational-candidate",
            "max_denominator": 100000,
            "configured_residual_gate": "1e-12",
            "uniqueness_gate": "1/(4*max_denominator^2)",
            "external_source_identity": "UNPROVED",
        },
    })
    return record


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


def iter_corpus(root=None, *, source_only=False):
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
            yield parse_ring(d, source_only=source_only)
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
