"""Untrusted Kac oracle backend -- Schellekens' Kac program (WZW / affine-Lie-algebra CFT).

An INDEPENDENT implementation (affine Lie algebra / Kac-Peterson, not our sympy Gauss sum)
that computes the central charge (and conformal weights, modular data) of WZW-model CFTs.
Used ONLY as an untrusted, non-authoritative oracle regression (like `singular_backend` /
`oracle`): it CORROBORATES an already-exact-verified UMTC's central charge for WZW-realizable
objects, and NEVER gates a verdict (ADR 0006). Absent-tolerant: `available()` is False -- and
the pipeline falls back to the literature reference table / E2 -- whenever the binary cannot be
set up or run here.

The binary ships in the repo as `Kac8.zip` (gitignored; a macOS/Linux universal executable).
Setup: extract it, clear `com.apple.quarantine` + ad-hoc codesign (macOS SIGKILLs an unsigned
quarantined binary), cache. It is driven interactively over a pty (from the Kac manual):
  Algebra <T> <rank> <level>   create the affine CFT (T in A..G, e.g. `Algebra A 1 1` = SU(2)_1)
  Browse Central charge        print c
  Quit
"""
import os
import re
import subprocess
import zipfile

_REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_ZIP = os.path.join(_REPO, "Kac8.zip")
_CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".kac_cache")
_BIN = os.path.join(_CACHE, "Kac8")


def _setup():
    """Extract + de-quarantine + ad-hoc-sign the Kac binary into a cache; True on success."""
    if os.path.exists(_BIN):
        return True
    if not os.path.exists(_ZIP):
        return False
    try:
        os.makedirs(_CACHE, exist_ok=True)
        with zipfile.ZipFile(_ZIP) as z, open(_BIN, "wb") as dst:
            dst.write(z.read("Kac8"))
        os.chmod(_BIN, 0o755)
        subprocess.run(["xattr", "-c", _BIN], capture_output=True)      # clear quarantine (macOS)
        subprocess.run(["codesign", "--force", "-s", "-", _BIN], capture_output=True)  # ad-hoc sign
        return True
    except Exception:                                                   # noqa: BLE001
        return False


def central_charge(algtype, rank, level, timeout=10):
    """The central charge Kac computes for the affine CFT (algtype, rank, level), as a float,
    or None if Kac cannot run. Untrusted -- corroboration only."""
    if not _setup():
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
        fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack("HHHH", 40, 120, 0, 0))

        def rd(sec):
            b, t = b"", time.time()
            while time.time() - t < sec:
                r, _, _ = select.select([fd], [], [], 0.25)
                if r:
                    try:
                        d = os.read(fd, 65536)
                    except OSError:
                        break
                    if not d:
                        break
                    b += d
            return b

        rd(2)                                                          # startup banner
        out = b""
        for cmd in ["Algebra %s %d %d" % (algtype, rank, level),
                    "Browse Central charge", "OK", "Quit"]:
            try:
                os.write(fd, (cmd + "\n").encode())
            except OSError:
                break
            time.sleep(0.2)
            out += rd(min(2.0, timeout / 4.0))
        try:
            os.kill(pid, 9)
        except Exception:                                              # noqa: BLE001
            pass
        m = re.search(r"Central charge\s+([0-9.]+)", out.decode("utf-8", "replace"))
        return float(m.group(1)) if m else None
    except Exception:                                                  # noqa: BLE001
        return None


def available():
    """True iff Kac can be set up AND runs here (test: SU(2)_1 -> c = 1)."""
    c = central_charge("A", 1, 1)
    return c is not None and abs(c - 1.0) < 1e-9


if __name__ == "__main__":
    print("Kac backend available:", available())
    for (t, r, l, name, exp) in [("A", 1, 1, "SU(2)_1 = semion", 1.0),
                                  ("G", 2, 1, "(G2)_1 = Fibonacci", 2.8),
                                  ("A", 1, 2, "SU(2)_2", 1.5)]:
        c = central_charge(t, r, l)
        print("  Algebra %s %d %d  (%s):  Kac c = %-8s  expect %s" % (t, r, l, name, c, exp))
