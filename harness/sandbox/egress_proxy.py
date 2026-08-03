#!/usr/bin/env python3
"""Allowlisting CONNECT proxy for the session sandbox.

Runs as a sidecar container on an internal-only docker network; the session
container's sole outbound route. Only HTTPS CONNECT to exactly-allowlisted
hostnames is tunneled; everything else is refused and logged. Stdlib only.
"""
import argparse, socket, sys, threading

def _log(line):
    sys.stderr.write(line + "\n")
    sys.stderr.flush()

def _refuse(conn, host, port):
    _log("REFUSED %s:%s" % (host, port))
    try:
        conn.sendall(b"HTTP/1.1 403 Forbidden\r\n\r\n")
    finally:
        conn.close()

def _pump(a, b):
    try:
        while True:
            data = a.recv(65536)
            if not data:
                break
            b.sendall(data)
    except OSError:
        pass
    finally:
        for s in (a, b):
            try:
                s.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass

def _handle(conn, allowed):
    try:
        head = b""
        while b"\r\n\r\n" not in head:
            chunk = conn.recv(4096)
            if not chunk:
                conn.close(); return
            head += chunk
            if len(head) > 65536:
                conn.close(); return
        line = head.split(b"\r\n", 1)[0].decode("latin-1")
        parts = line.split()
        if len(parts) != 3 or parts[0] != "CONNECT" or ":" not in parts[1]:
            _log("REFUSED non-CONNECT: %s" % line[:120])
            conn.sendall(b"HTTP/1.1 405 Method Not Allowed\r\n\r\n")
            conn.close(); return
        host, port_s = parts[1].rsplit(":", 1)
        if host.lower() not in allowed:
            _refuse(conn, host, port_s); return
        try:
            upstream = socket.create_connection((host, int(port_s)), timeout=30)
        except OSError as e:
            _log("UPSTREAM-FAIL %s:%s %s" % (host, port_s, e))
            conn.sendall(b"HTTP/1.1 502 Bad Gateway\r\n\r\n")
            conn.close(); return
        _log("TUNNEL %s:%s" % (host, port_s))
        conn.sendall(b"HTTP/1.1 200 Connection Established\r\n\r\n")
        t = threading.Thread(target=_pump, args=(upstream, conn), daemon=True)
        t.start()
        _pump(conn, upstream)
    except OSError:
        conn.close()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=3128)
    ap.add_argument("--allow", action="append", default=[])
    args = ap.parse_args()
    allowed = frozenset(h.lower() for h in args.allow)
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(("0.0.0.0", args.port))
    srv.listen(64)
    _log("PROXY-READY port=%d allow=%s" % (args.port, ",".join(sorted(allowed))))
    while True:
        conn, _ = srv.accept()
        threading.Thread(target=_handle, args=(conn, allowed), daemon=True).start()

if __name__ == "__main__":
    main()
