"""Compile the report with a supplied Tectonic 0.15 binary.

Usage (in instrMCPdev):
  python scripts/compile_report.py --engine /path/to/tectonic

This fallback keeps Tectonic's cache/format writes in the temporary directory. Its test-root
setting changes cache locations; an explicit production TeX bundle is used.
A loopback-only HTTP relay lets Python requests handle TLS for the official
bundle, because the downloaded macOS binary rejected this machine's certificate
configuration. The relay forwards only requests for the specified public bundle.
It never disables TLS verification. No home-directory configuration is changed.
"""
import argparse
import hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import subprocess
import tempfile
import threading
from urllib.parse import urlsplit

import requests

ROOT = Path(__file__).resolve().parents[1]
BUNDLE_ORIGIN = "https://relay.fullyjustified.net"
BUNDLE_PATH = "/default_bundle_v33.tar"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--engine", required=True)
    ap.add_argument("--local-bundle", action="store_true",
                    help="Use the official bundle subset fetched by prepare_tex_bundle.py.")
    args = ap.parse_args()
    cache = Path(tempfile.gettempdir()) / "b905-tectonic-cache"
    cache.mkdir(exist_ok=True)
    events = []
    upstream = requests.Session()

    class Relay(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def forward(self, head=False):
            if not urlsplit(self.path).path.startswith(BUNDLE_PATH):
                self.send_error(404)
                return
            headers = {"Accept-Encoding": "identity"}
            if self.headers.get("Range"):
                headers["Range"] = self.headers["Range"]
            try:
                with upstream.request("HEAD" if head else "GET",
                                      BUNDLE_ORIGIN + self.path, headers=headers,
                                      stream=True, timeout=40, allow_redirects=True) as response:
                    events.append({"method": "HEAD" if head else "GET",
                                   "path": self.path, "range": headers.get("Range"),
                                   "status": response.status_code, "url": response.url})
                    self.send_response(response.status_code)
                    for key in ("Content-Type", "Content-Length", "Content-Range",
                                "Accept-Ranges", "ETag", "Last-Modified"):
                        if key in response.headers:
                            self.send_header(key, response.headers[key])
                    self.end_headers()
                    if not head:
                        for chunk in response.iter_content(1024 * 256):
                            self.wfile.write(chunk)
            except Exception as exc:
                events.append({"path": self.path, "error": repr(exc)})
                self.send_error(502)

        def do_GET(self):
            self.forward()

        def do_HEAD(self):
            self.forward(head=True)

    server = None
    if args.local_bundle:
        bundle = Path(tempfile.gettempdir()) / "b905-tex-bundle"
        assert (bundle / "SHA256SUM").exists(), "Run prepare_tex_bundle.py first."
        bundle_args = ["--bundle", str(bundle)]
    else:
        server = ThreadingHTTPServer(("<local-host>", 0), Relay)
        worker = threading.Thread(target=server.serve_forever, daemon=True)
        worker.start()
        bundle_args = ["--web-bundle", f"<local-bundle-url>:{server.server_port}{BUNDLE_PATH}"]
    env = os.environ.copy()
    env.update(TECTONIC_CACHE_DIR=str(cache), TECTONIC_INTERNAL_TEST_ROOT=str(cache),
               SOURCE_DATE_EPOCH="1792195200")
    engine = Path(args.engine).resolve()
    command = [str(engine), "-X", "compile", *bundle_args,
               "--outdir", "results", "--keep-logs", "--keep-intermediates",
               "B905_DECISION.tex"]
    out = ROOT / "results"
    out.mkdir(exist_ok=True)
    try:
        with (out / "latex_build.txt").open("w") as log:
            run = subprocess.run(command, cwd=ROOT, env=env, stdout=log,
                                 stderr=subprocess.STDOUT, timeout=600)
    finally:
        if server is not None:
            server.shutdown()
            server.server_close()
        upstream.close()
        (out / "latex_bundle_requests.json").write_text(json.dumps(events, indent=2) + "\n")
    pdf = out / "B905_DECISION.pdf"
    report = {"command": command, "exit_code": run.returncode,
              "engine_sha256": hashlib.sha256(engine.read_bytes()).hexdigest(),
              "production_bundle": BUNDLE_ORIGIN + BUNDLE_PATH,
              "local_bundle_subset": args.local_bundle,
              "tex_sha256": hashlib.sha256((ROOT / "B905_DECISION.tex").read_bytes()).hexdigest(),
              "pdf_exists": pdf.exists()}
    if pdf.exists():
        report["pdf_sha256"] = hashlib.sha256(pdf.read_bytes()).hexdigest()
    (out / "latex_build.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))
    if run.returncode:
        print((out / "latex_build.txt").read_text()[-6000:])
    raise SystemExit(run.returncode)


if __name__ == "__main__":
    main()
