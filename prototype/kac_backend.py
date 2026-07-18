"""Local Kac driver (Schellekens' Kac program) -- a DEVELOPMENT-TIME test-set generator, NOT a
runtime dependency, and NOT redistributed with this repo.

Kac is third-party software (Bert Schellekens, NIKHEF; https://www.nikhef.nl/~t58/kac.html); we
do not have the right to bundle it. It is invoked from a LOCAL copy -- set the KAC_BIN
environment variable to your Kac executable -- to DETERMINISTICALLY COMPUTE the modular data
(central charge, exact conformal weights -> twists, ...) of the known low-rank WZW/coset UMTCs.
That computed data, written to `fixtures/kac_reference.json` by `gen_kac_reference.py`, becomes
our reference TEST SET: we recompute the public/literature numbers OURSELVES with an independent
deterministic tool rather than trust them. The runtime oracle regression reads that committed
DATA, never this binary -- so nothing here is a verification dependency (ADR 0006).

macOS note: a downloaded Kac binary is SIGKILLed as an unsigned quarantined file; this driver
clears com.apple.quarantine + ad-hoc-codesigns the KAC_BIN copy in place (idempotent).

Protocol (from the Kac manual, driven over a pty): interactive '>' prompt;
  Algebra <T> <rank> <level>   create the affine CFT (T in A..G; e.g. `Algebra A 1 1` = SU(2)_1)
  Display                      label / Dynkin / real weight / RATIONAL conformal weight (Wts.)
  Browse Central charge        print c
  Quit
"""
import os
import re

_BIN = os.environ.get("KAC_BIN")


def _runnable():
    """True iff a local Kac binary is configured (KAC_BIN) and made runnable (de-quarantined
    + ad-hoc-signed in place, macOS). Never touches the repo."""
    if not _BIN or not os.path.exists(_BIN):
        return False
    try:
        import subprocess
        os.chmod(_BIN, 0o755)
        subprocess.run(["xattr", "-c", _BIN], capture_output=True)
        subprocess.run(["codesign", "--force", "-s", "-", _BIN], capture_output=True)
        return True
    except Exception:                                                  # noqa: BLE001
        return False


def _run_session(cmds, per_cmd=1.5):
    """Drive Kac over a pty with the command list; return its full text output, or None."""
    if not _runnable():
        return None
    try:
        import pty
        import select
        import time
        import struct
        import fcntl
        import termios
        pid, fd = pty.fork()
        if pid == 0:                                                    # child: run Kac in the pty
            os.environ["TERM"] = "xterm"
            os.execv(_BIN, [_BIN])
        fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack("HHHH", 80, 200, 0, 0))

        def rd(sec, idle=0.5):
            """Read until `idle` seconds pass with no new data (Kac finished the reply), capped at
            `sec`.  Returning on idle instead of always waiting the full window keeps the output
            complete but makes each command ~instant against the local binary."""
            b, t, last = b"", time.time(), time.time()
            while time.time() - t < sec:
                r, _, _ = select.select([fd], [], [], 0.1)
                if r:
                    try:
                        d = os.read(fd, 65536)
                    except OSError:
                        break
                    if not d:
                        break
                    b += d
                    last = time.time()
                elif time.time() - last > idle:
                    break
            return b

        rd(2)                                                          # startup banner
        out = b""
        for cmd in cmds:
            try:
                os.write(fd, (cmd + "\n").encode())
            except OSError:
                break
            time.sleep(0.2)
            out += rd(per_cmd)
        try:
            os.kill(pid, 9)
        except Exception:                                              # noqa: BLE001
            pass
        return out.decode("utf-8", "replace")
    except Exception:                                                  # noqa: BLE001
        return None


def _parse_c(out):
    m = re.search(r"Central charge\s+([0-9.]+)", out or "")
    return float(m.group(1)) if m else None


def _parse_weights(out):
    import sympy
    weights = []
    for line in (out or "").splitlines():
        toks = line.split()
        if len(toks) >= 4 and toks[0].isdigit() and re.fullmatch(r"-?\d+(/\d+)?", toks[-1]):
            weights.append(sympy.Rational(toks[-1]))
    return weights or None


def _parse_qdims(out):
    """Quantum dimensions d_a = S(0,a)/S(0,0) from Kac's `S` command (row 0 is real positive)."""
    row0 = {}
    for m in re.finditer(r"S\(0,(\d+)\)\s*=\s*(-?[0-9.]+)", out or ""):
        row0[int(m.group(1))] = float(m.group(2))
    if 0 not in row0 or abs(row0[0]) < 1e-12:
        return None
    return [row0[a] / row0[0] for a in sorted(row0)] or None


def modular_data(algtype, rank, level):
    """Central charge, exact conformal weights, AND quantum dimensions of (algtype, rank, level) in
    ONE Kac session.  Returns (c_float, [sympy.Rational h], [float d]) (any component None on
    failure).  Topological twists theta_a = exp(2 pi i h_a)."""
    out = _run_session(["Algebra %s %d %d" % (algtype, rank, level),
                        "Display", "S", "Browse Central charge", "OK", "Quit"], per_cmd=2.0)
    if out is None:
        return (None, None, None)
    return (_parse_c(out), _parse_weights(out), _parse_qdims(out))


def central_charge(algtype, rank, level):
    """Kac's central charge for the affine CFT (algtype, rank, level) as a float, or None."""
    out = _run_session(["Algebra %s %d %d" % (algtype, rank, level),
                        "Browse Central charge", "OK", "Quit"])
    return _parse_c(out) if out is not None else None


def conformal_weights(algtype, rank, level):
    """The EXACT (rational) conformal weights h of the primaries, as sympy Rationals, from the
    `Wts.` column of Kac's `Display`. Topological twists are theta = exp(2 pi i h). None on
    failure."""
    out = _run_session(["Algebra %s %d %d" % (algtype, rank, level), "Display", "Quit"], per_cmd=2.0)
    return _parse_weights(out) if out is not None else None


def twists(algtype, rank, level):
    """Topological twists theta_a = exp(2 pi i h_a) from Kac's exact conformal weights, or None."""
    import sympy
    hs = conformal_weights(algtype, rank, level)
    if hs is None:
        return None
    return [sympy.exp(2 * sympy.I * sympy.pi * h) for h in hs]


def available():
    """True iff a local Kac (KAC_BIN) runs here (test: SU(2)_1 -> c = 1)."""
    c = central_charge("A", 1, 1)
    return c is not None and abs(c - 1.0) < 1e-9


if __name__ == "__main__":
    if not _BIN:
        print("KAC_BIN is not set. Kac is Schellekens' software, kept LOCAL and not bundled.")
        print("Set KAC_BIN to your local Kac executable to use this dev-time generator driver.")
    else:
        print("Kac (KAC_BIN=%s) available:" % _BIN, available())
        for (t, r, l, name) in [("A", 1, 1, "SU(2)_1"), ("G", 2, 1, "(G2)_1"), ("A", 1, 2, "SU(2)_2")]:
            print("  Algebra %s %d %d (%s): c=%s  h=%s" % (
                t, r, l, name, central_charge(t, r, l), conformal_weights(t, r, l)))
