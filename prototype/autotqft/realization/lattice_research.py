"""Public-source retrieval and confined proposal diagnostics, without verdicts.

The first retrieval consumer is the public arXiv API and article service.
The first execution backend is macOS Seatbelt with denied reads, writes,
network and child processes except the explicit runtime/input/output grants.
An unavailable backend never falls back to ordinary subprocess execution.
"""

from __future__ import annotations

from html.parser import HTMLParser
import base64
import importlib.util
import json
import math
import os
from pathlib import Path
import re
import signal
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

import jsonschema


MAX_SOURCE_BYTES = 8 * 1024 * 1024
MAX_OUTPUT_BYTES = 4 * 1024 * 1024
MAX_SECONDS = 900
ATOM = "{http://www.w3.org/2005/Atom}"
OPEN_SEARCH = "{http://a9.com/-/spec/opensearch/1.1/}"
ARXIV_ID = r"(?:[0-9]{4}\.[0-9]{4,5}|[a-z-]+(?:\.[A-Z]{2})?/[0-9]{7})(?:v[1-9][0-9]*)?"

PDF_VIEW_PARAMETERS = {
    "pdf_page": {"type": "integer", "minimum": 0,
                 "description": "Render this zero-based page of a registered original PDF, including diagrams. No text offsets or JSON selection apply."},
    "dpi": {"type": "integer", "minimum": 72, "maximum": 300,
            "description": "PDF raster resolution, default 150 dpi. Pages exceeding 10 million pixels or the confined output budget are refused, never silently cropped."},
}

# Parse and rasterize original documents inside the existing diagnostic
# confinement. No PDF action, embedded attachment or external link is executed.
_PDF_VIEW_CODE = b'''import base64,json,os
from pathlib import Path
import pymupdf
request=json.loads(Path("request.json").read_text())
with pymupdf.open("input.pdf") as document:
 result={"renderer":"PyMuPDF","renderer_version":pymupdf.__version__,"total_pages":len(document)}
 if document.needs_pass:
  result.update(status="unavailable",reason="Encrypted PDF requires a password.")
 elif request["pdf_page"]>=len(document):
  result.update(status="invalid_request",reason="PDF page index exceeds the document.")
 else:
  page=document[request["pdf_page"]]
  result.update(pdf_page=request["pdf_page"],dpi=request["dpi"],
   next_page=request["pdf_page"]+1 if request["pdf_page"]+1<len(document) else None,
   page_rect=list(page.rect),media_box=list(page.mediabox),crop_box=list(page.cropbox),rotation=page.rotation)
  extent=(page.rect*pymupdf.Matrix(request["dpi"]/72,request["dpi"]/72)).irect
  if extent.width*extent.height>10000000:
   result.update(status="resource_limit",reason="Requested page exceeds 10000000 raster pixels.")
  else:
   pix=page.get_pixmap(dpi=request["dpi"],colorspace=pymupdf.csRGB,alpha=False,annots=True)
   result.update(status="rendered",width=pix.width,height=pix.height,
    png_base64=base64.b64encode(pix.tobytes("png")).decode("ascii"))
 Path(os.environ["RESEARCH_OUTPUT"],"page.json").write_text(json.dumps(result))
'''


def pdf_page(raw, params):
    """View one authorized PDF page, with original and rendered byte bindings."""
    from autotqft.realization.lattice_task import binding, json_text

    page, dpi = params.get("pdf_page"), params.get("dpi", 150)
    if (type(page) is not int or page < 0 or type(dpi) is not int or not 72 <= dpi <= 300 or
            any(key in params for key in ("offset", "characters", "json_path", "json_paths"))):
        raise ValueError("PDF viewing needs pdf_page and optional dpi, without text or JSON navigation.")
    if not raw.startswith(b"%PDF-"):
        raise ValueError("The selected resource does not contain a PDF header.")
    result = {**binding(raw), "pdf_page": page, "dpi": dpi,
              "view_scope": "Visible PDF page with annotations; no OCR or mathematical interpretation. Original source bytes remain authoritative. The model host may rescale the displayed attachment."}
    if importlib.util.find_spec("pymupdf") is None:
        return {**result, "status": "unavailable", "reason": "Optional PyMuPDF is unavailable in the selected Python runtime."}
    execution, files = isolated_python(_PDF_VIEW_CODE,
        {"input.pdf": raw, "request.json": json_text({"pdf_page": page, "dpi": dpi}).encode()},
        ["page.json"], seconds=30)
    result.update(execution=execution, renderer_code_binding=binding(_PDF_VIEW_CODE))
    if execution["status"] != "completed":
        return {**result, "status": execution["status"], "reason": "Confined PDF rendering did not complete."}
    rendered = json.loads(files["output-page.json"])
    if rendered["status"] != "rendered":
        return {**result, **rendered}
    encoded = rendered.pop("png_base64")
    png = base64.b64decode(encoded, validate=True)
    if not png.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError("The PDF renderer did not return PNG bytes.")
    return {**result, **rendered, "pdf_image": {"media_type": "image/png", "data": encoded, **binding(png)}}


class ResearchRecords:
    """The shared write-once research store for prepared research sessions."""

    def __init__(self, root):
        self.root = Path(root)
        self.root.mkdir(exist_ok=False)
        self.resources = {}

    def _store(self, resource, raw):
        """Only internally constructed keys reach this write-once boundary."""
        path = self.root / resource
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as stream:
            stream.write(raw)
        self.resources[resource] = bytes(raw)

    def record_research(self, operation, result, files):
        """Retain full source/calculation bytes separately from scientific checks."""
        from autotqft.realization.lattice_task import binding, json_text

        prefix = "research/%04d/" % (len(self.ledger["research"]) + 1)
        refs = []
        for name, raw in files.items():
            key = prefix + name
            self._store(key, raw)
            refs.append({"resource": key, **binding(raw)})
        record = {"operation": operation, **result, "files": refs,
                  "research_authority": "research_material_not_independent_check_or_phase_evidence"}
        key = prefix + "record.json"
        self._store(key, json_text(record).encode("utf-8"))
        self.ledger["research"].append({"resource": key, **binding(self.resources[key])})
        return {"resource": key, **record}


def _public_url(url):
    parsed = urllib.parse.urlsplit(url)
    if (parsed.scheme != "https" or parsed.hostname not in {"arxiv.org", "export.arxiv.org"}
            or parsed.username or parsed.password or parsed.port not in {None, 443}
            or not (parsed.path == "/api/query" or
                    re.fullmatch(r"/(?:abs|html|pdf)/" + ARXIV_ID, parsed.path))):
        raise ValueError("Only the public arXiv API and article URLs are supported.")
    return url


class _Redirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return super().redirect_request(req, fp, code, msg, headers, _public_url(newurl))


def retrieve(url):
    """GET a constructed public URL without credentials, cookies or env proxies."""
    _public_url(url)
    request = urllib.request.Request(url, headers={"User-Agent": "autoTQFT-research/0.1",
                                                 "Accept-Encoding": "identity"})
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), _Redirect())
    began = time.monotonic()
    try:
        with opener.open(request, timeout=20) as response:
            chunks, length = [], 0
            while True:
                chunk = response.read(min(65536, MAX_SOURCE_BYTES + 1 - length))
                if not chunk:
                    break
                chunks.append(chunk)
                length += len(chunk)
                if length > MAX_SOURCE_BYTES or time.monotonic() - began > 25:
                    return {"status": "resource_limit", "url": url,
                            "reason": "Source byte or retrieval-time budget exceeded."}, b""
            return {"status": "retrieved", "url": url, "final_url": response.url,
                    "http_status": response.status,
                    "content_type": response.headers.get_content_type()}, b"".join(chunks)
    except urllib.error.HTTPError as exc:
        return {"status": "unavailable", "url": url, "http_status": exc.code}, b""
    except (urllib.error.URLError, TimeoutError, socket.timeout, OSError, ValueError) as exc:
        return {"status": "unavailable", "url": url, "reason": type(exc).__name__}, b""


def search_arxiv(query, start=0, count=8):
    """Return one explicitly paginated metadata search, never a coverage claim."""
    url = "https://export.arxiv.org/api/query?" + urllib.parse.urlencode(
        {"search_query": query, "start": start, "max_results": count,
         "sortBy": "relevance", "sortOrder": "descending"})
    result, raw = retrieve(url)
    result.update(query=query, start=start, requested_count=count,
                  scope="arXiv metadata search; neither exhaustive literature nor novelty verification")
    files = {"response.xml": raw} if raw else {}
    if result["status"] != "retrieved":
        return result, files
    try:
        feed = ET.fromstring(raw)
        total = int(feed.findtext(OPEN_SEARCH + "totalResults"))
        entries = []
        for entry in feed.findall(ATOM + "entry"):
            identifier = entry.findtext(ATOM + "id", "").split("/abs/")[-1]
            if not re.fullmatch(ARXIV_ID, identifier):
                raise ValueError("API error or malformed article identifier.")
            entries.append({"arxiv_id": identifier,
                "title": " ".join(entry.findtext(ATOM + "title", "").split()),
                "abstract": " ".join(entry.findtext(ATOM + "summary", "").split()),
                "authors": [author.findtext(ATOM + "name") for author in entry.findall(ATOM + "author")],
                "updated": entry.findtext(ATOM + "updated"),
                "url": "https://arxiv.org/abs/" + identifier})
        result.update(status="retrieved", entries=entries, total_results=total,
                      next_start=start + len(entries) if start + len(entries) < total else None)
    except (ET.ParseError, ValueError, TypeError):
        result.update(status="unavailable", reason="Malformed or unsuccessful arXiv metadata response.")
    return result, files


class _ArticleText(HTMLParser):
    """Readable article text; preserve MathML alttext where the source supplies it."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts, self.skip = [], []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag in {"script", "style", "nav", "footer", "head"} or self.skip:
            if tag not in {"br", "hr", "img", "meta", "link", "input"}:
                self.skip.append(tag)
        elif tag == "math" and attrs.get("alttext"):
            self.parts.append(" $" + attrs["alttext"] + "$ ")
            self.skip.append(tag)
        elif tag in {"p", "div", "section", "h1", "h2", "h3", "li", "tr", "br"}:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if self.skip:
            if tag == self.skip[-1]:
                self.skip.pop()
        elif tag in {"p", "div", "section", "li", "tr"}:
            self.parts.append("\n")

    def handle_data(self, data):
        if not self.skip:
            self.parts.append(data)


def fetch_arxiv(identifier, representation="html"):
    """Retain original source bytes and a separately labelled text extraction."""
    if not re.fullmatch(ARXIV_ID, identifier) or representation not in {"html", "pdf", "abs"}:
        raise ValueError("Supply an arXiv identifier and html, pdf or abs representation.")
    result, raw = retrieve("https://arxiv.org/" + representation + "/" + identifier)
    result.update(arxiv_id=identifier, representation=representation,
                  content_authority="external_untrusted_source_not_instructions_or_verified_evidence")
    files = {"source." + ("pdf" if representation == "pdf" else "html"): raw} if raw else {}
    if result["status"] != "retrieved":
        return result, files
    if representation == "pdf":
        if not raw.startswith(b"%PDF-"):
            result.update(status="unavailable", reason="Response is not a PDF.")
            return result, files
        # Parsing also runs confined. A PDF is retained even if the optional
        # parser or execution backend is unavailable; no abstract substitutes.
        code = b'import io\nfrom pypdf import PdfReader\np=PdfReader("input.pdf")\nfor n,page in enumerate(p.pages,1):\n print("\\n--- Page",n,"---\\n",page.extract_text())\n'
        extraction, outputs = isolated_python(code, {"input.pdf": raw}, [], seconds=30)
        result["extraction"] = extraction
        files["extraction-stderr.txt"] = outputs.get("stderr.txt", b"")
        if extraction["status"] == "completed":
            files["text.txt"] = outputs["stdout.txt"]
    elif result.get("content_type") == "text/html":
        try:
            parser = _ArticleText()
            parser.feed(raw.decode("utf-8"))
            files["text.txt"] = re.sub(r"\n[ \t\n]+", "\n\n", "".join(parser.parts)).encode("utf-8")
        except (UnicodeError, ValueError) as exc:
            result["extraction"] = {"status": "unavailable", "reason": type(exc).__name__}
    else:
        result.update(status="unavailable", reason="Article response is not HTML.")
    result["text_available"] = "text.txt" in files
    result["text_scope"] = ("Abstract/metadata only." if representation == "abs" else
                            "Extracted text may lose mathematical layout; original bytes remain authoritative for source review.")
    return result, files


def execution_capability():
    raw = os.environ.get('AUTOTQFT_EXECUTION_THREADS')
    if raw is not None and not re.fullmatch(r'[1-9][0-9]*', raw):
        raise ValueError('Execution thread allocation must be a positive integer.')
    threads = int(raw) if raw is not None else os.cpu_count()
    if threads is None:
        raise ValueError('Execution CPU capacity is unavailable.')
    return {"backend": "macos-seatbelt", "available": sys.platform == "darwin" and Path("/usr/bin/sandbox-exec").is_file(),
            "network": "denied", "child_processes": "denied", "environment": "explicit_clean_allowlist",
            "max_seconds": MAX_SECONDS, "max_output_bytes_per_file": MAX_OUTPUT_BYTES,
            "polled_resident_bytes": 2 * 1024**3,
            "threads": threads,
            "thread_allocation_source": "execution_grant" if raw is not None else "logical_cpu_capacity_hint",
            "memory_limit_scope": "RSS sampled every 0.1 seconds; transient overshoot is possible",
            "authority": "proposal_diagnostic_only_not_independent_verification_or_blind_numerics"}


def isolated_python(code, inputs, outputs, *, seconds=30, output_bytes=MAX_OUTPUT_BYTES):
    """Run one diagnostic with only copied inputs and declared output files.

    stdout/stderr are private capture descriptors. The child cannot read them
    back, access other sessions, inherit login settings, or spawn descendants.
    Runtime libraries are trusted local installation inputs, never drafts.
    """
    capability = execution_capability()
    result = {"status": "unavailable", "execution": capability}
    files = {"code.txt": code, **{"input-" + name: raw for name, raw in inputs.items()}}
    if not capability["available"]:
        return {**result, "reason": "No qualified confined execution backend on this platform."}, files
    import resource  # The qualified backend is POSIX; unavailable hosts need no POSIX import.
    if (type(seconds) is not int or not 1 <= seconds <= MAX_SECONDS or
            type(output_bytes) is not int or not MAX_OUTPUT_BYTES <= output_bytes <= 64 * 1024 * 1024 or
            len(outputs) > 8 or len(set(outputs)) != len(outputs) or
            any(not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]*", n) or ".." in n
                for n in [*inputs, *outputs])):
        raise ValueError("Invalid diagnostic limits or flat input/output names.")
    began = time.monotonic()
    with tempfile.TemporaryDirectory(prefix="autotqft-research-") as temporary:
        root = Path(temporary).resolve()
        source, destination = root / "inputs", root / "outputs"
        source.mkdir()
        destination.mkdir()
        (source / "code.txt").write_bytes(code)
        for name, raw in inputs.items():
            if name == "code.txt":
                raise ValueError("Reserved diagnostic input name.")
            (source / name).write_bytes(raw)
        executable = Path(sys.executable).resolve()
        executables = [executable]
        # Framework Python's venv entrypoint execs its app binary before user
        # code runs. Permit that exact runtime, while process-fork stays denied.
        framework = Path(sys.base_prefix).resolve() / "Resources/Python.app/Contents/MacOS/Python"
        if framework.is_file():
            executables.append(framework.resolve())
        runtime = [str(Path(sys.base_prefix).resolve()), str(Path(sys.prefix).resolve()),
                   "/System/Library", "/usr/lib", "/private/var/db/dyld"]
        quote = lambda path: json.dumps(str(path), ensure_ascii=False)
        read_roots = " ".join("(subpath " + quote(path) + ")" for path in [*runtime, source, destination])
        write_files = " ".join("(literal " + quote(destination / name) + ")" for name in outputs)
        profile = ('(version 1)\n(deny default)\n'
                   '(allow process-exec ' + ' '.join('(literal ' + quote(p) + ')' for p in executables) + ')\n'
                   '(allow file-read* (literal "/") ' + read_roots + ')\n'
                   '(allow file-read-metadata)\n(allow sysctl-read)\n'
                   '(allow mach-lookup (global-name "com.apple.system.logger"))\n'
                   '(allow file-read* file-write* (literal "/dev/null"))\n' +
                   ('(allow file-write* ' + write_files + ')\n' if outputs else ''))
        (root / "profile.sb").write_text(profile)
        # -I excludes environment settings and user-site imports. The selected
        # interpreter's own installed packages are trusted runtime inputs and
        # remain read-only. Use its venv entrypoint, not a hand-built import path.
        runner = "import runpy; runpy.run_path(" + repr(str(source / "code.txt")) + ",run_name='__main__')"
        from autotqft.realization.numerical_execution import THREAD_ENV
        env = {"PATH": "/usr/bin:/bin", "TMPDIR": str(destination),
               "RESEARCH_OUTPUT": str(destination),
               **{key: str(capability['threads']) for key in THREAD_ENV}}

        def limits():
            # RLIMIT_CPU counts aggregate CPU time across threads, while the
            # request's seconds and polling deadline are elapsed wall time.
            for kind, value in ((resource.RLIMIT_CPU, math.ceil(seconds)*capability['threads']),
                                (resource.RLIMIT_FSIZE, output_bytes),
                                (resource.RLIMIT_NOFILE, 64), (resource.RLIMIT_CORE, 0)):
                resource.setrlimit(kind, (value, value))

        with (root / "stdout").open("wb") as stdout, (root / "stderr").open("wb") as stderr:
            try:
                child = subprocess.Popen(["/usr/bin/sandbox-exec", "-f", str(root / "profile.sb"),
                    sys.executable, "-I", "-B", "-c", runner], cwd=source, env=env,
                    stdin=subprocess.DEVNULL, stdout=stdout, stderr=stderr,
                    close_fds=True, start_new_session=True, preexec_fn=limits)
            except (OSError, subprocess.SubprocessError) as exc:
                return {**result, "reason": "Confined process launch failed: " + type(exc).__name__}, files
            status, peak_rss = "execution_failed", 0
            try:
                while child.poll() is None:
                    sampled = subprocess.run(["/bin/ps", "-o", "rss=", "-p", str(child.pid)],
                        capture_output=True, text=True, timeout=2, env={"PATH": "/usr/bin:/bin"})
                    if sampled.returncode == 0:
                        peak_rss = max(peak_rss, int(sampled.stdout.strip()) * 1024)
                    elif child.poll() is None:
                        raise OSError("Unable to sample diagnostic memory.")
                    if time.monotonic() - began >= seconds or peak_rss > capability["polled_resident_bytes"]:
                        status = "resource_limit"
                        break
                    try:
                        child.wait(timeout=0.1)
                    except subprocess.TimeoutExpired:
                        pass
                if status != "resource_limit" and child.poll() is not None:
                    status = "completed" if child.returncode == 0 else "execution_failed"
            except (OSError, ValueError, subprocess.SubprocessError) as exc:
                status = "implementation_failure"
                result["reason"] = "Diagnostic resource observation failed: " + type(exc).__name__
            finally:
                if child.poll() is None:
                    try:
                        os.killpg(child.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass  # The owned process exited between observation and termination.
                exit_code = child.wait()
        for name in ("stdout", "stderr"):
            files[name + ".txt"] = (root / name).read_bytes()
            if len(files[name + ".txt"]) >= output_bytes:
                status = "resource_limit"
        if exit_code in {-signal.SIGXCPU, -signal.SIGXFSZ}:
            status = "resource_limit"
        missing = []
        for name in outputs:
            path = destination / name
            if not path.exists():
                missing.append(name)
            elif path.is_symlink() or not path.is_file() or path.stat().st_nlink != 1:
                status = "invalid_output"
            else:
                files["output-" + name] = path.read_bytes()
        if missing and status == "completed":
            status = "incomplete_output"
        result.update(status=status, exit_code=exit_code, seconds=round(time.monotonic() - began, 3),
                      requested_seconds=seconds, peak_sampled_rss=peak_rss, missing_outputs=missing)
        return result, files


# Shared tool arguments for selecting physical Hamiltonian columns. These are
# diagnostic allocations; they do not restrict the physical model contract.
PHYSICAL_ACTION_STATES = {"type": "array", "minItems": 1, "maxItems": 16,
                  "items": {"type": "array", "items": {"oneOf": [
                      {"type": "integer", "minimum": 0},
                      {"type": "array", "minItems": 1,
                       "items": {"type": "integer", "minimum": 0}}]}}}
PHYSICAL_ACTION_PARAMETERS = {"model": {"type": "string", "minLength": 1, "pattern": r"\S", "description": "Model draft name, drafts/NAME, or exact registered model resource."},
       "states": {"oneOf": [PHYSICAL_ACTION_STATES,
                             {"type": "string", "minLength": 1, "pattern": r"\S"}],
                  "description": "Product kets, or a JSON draft/registered resource containing the same array (including a calculation output). Uses the model's reference factor order, also returned with the action. Each finite factor uses its zero-based basis index; each unrestricted boson factor uses its occupation vector. All destinations are retained, including those outside the supplied kets."},
       "seconds": {"type": "integer", "minimum": 1, "maximum": 60}}


def physical_action(raw, states, *, seconds=30):
    """Return exact physical columns and retained execution bytes in confinement.

    The same qualified interpreter serves research and check contexts. Its
    action is one side of source conformance, not an independent source
    derivation, interpreter qualification or numerical phase assessment.
    """
    from importlib.resources import files as package_files
    from autotqft.realization.lattice_task import binding, json_text

    # Inline arrays are checked by the tool schema. A registered JSON document
    # crosses the same boundary here; keep its original bytes in the calculation.
    if isinstance(states, bytes):
        try:
            jsonschema.validate(json.loads(states), PHYSICAL_ACTION_STATES)
        except jsonschema.ValidationError as exc:
            raise ValueError(f"Saved states violate {exc.validator} at {exc.json_path}; required {exc.validator_value!r}.") from exc
        states_raw = states
    else:
        states_raw = json_text(states).encode()

    # Copy only the public physical interpreter's source closure into the
    # existing confined runtime. Relative imports use a private package;
    # neither a checkout read grant nor an import search-path change is needed.
    modules = ("expressions", "geometry", "operators", "couplings", "model")
    code = ("""import importlib.util, json, os, sys, types
from pathlib import Path
package = types.ModuleType('_physical_lattice')
package.__path__ = []
sys.modules[package.__name__] = package
for name in MODULES:
    qualified = package.__name__ + '.' + name
    spec = importlib.util.spec_from_file_location(qualified, name + '.py')
    module = importlib.util.module_from_spec(spec)
    sys.modules[qualified] = module
    spec.loader.exec_module(module)
from _physical_lattice.expressions import load
from _physical_lattice.model import interpret
try:
    document = load('model.json')
    if not isinstance(document, dict) or document.get('format') != 'lattice-model@v2':
        raise ValueError('This operation requires lattice-model@v2.')
    model = interpret(document)
    states = [tuple(tuple(q) if isinstance(q, list) else q for q in state)
              for state in json.loads(Path('states.json').read_text())]
    columns = []
    for state in states:
        entries = model.column(state)
        columns.append({'ket': state, 'entries': [
            {'ket': destination, 'amplitude': str(amplitude)}
            for destination, amplitude in sorted(entries.items())]})
    result = {'status': 'computed', 'full_dimension': model.dimension,
              'factors': [{'cell': cell, 'basis': basis, 'space': space}
                          for (cell, basis), space in zip(model.geometry.factors, model.assignment)],
              'columns': columns, 'column_count': len(columns),
              'entries_per_column': [len(c['entries']) for c in columns],
              'amplitude_format': 'exact SymPy expression text',
              'action_scope': 'complete H action on each supplied ket; no projection'}
except (ValueError, KeyError, TypeError, RecursionError) as exc:
    result = {'status': 'unsupported_or_invalid', 'reason': str(exc)}
result['phase_assessment'] = 'not_assessed'
Path(os.environ['RESEARCH_OUTPUT'], 'action.json').write_text(json.dumps(result, sort_keys=True, indent=1)+'\\n')
""").replace("MODULES", repr(modules)).encode()
    inputs = {name + ".py": package_files("autotqft.lattice").joinpath(name + ".py").read_bytes()
              for name in modules}
    inputs.update({"model.json": raw, "states.json": states_raw})
    result, files = isolated_python(code, inputs, ["action.json"], seconds=seconds)
    result.update(model_binding=binding(raw))
    if result["status"] == "completed" and "output-action.json" in files:
        result["action"] = {key: value for key, value in json.loads(files["output-action.json"]).items()
                            if key not in {"columns", "factors"}}
    return result, files
