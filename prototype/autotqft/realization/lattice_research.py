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
from importlib.resources import files as package_files
import json
import os
from pathlib import Path
import re
import socket
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

import jsonschema

from autotqft.backends import confined
from autotqft.lattice import materials


MAX_SOURCE_BYTES = 8 * 1024 * 1024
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
    execution, files = confined.isolated_python(_PDF_VIEW_CODE,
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

    def __init__(self, root, *, products=None):
        self.products = Path(products) if products is not None else Path(root)
        self.root = Path(root)
        self.root.mkdir(exist_ok=False)
        self.resources = materials.Files()

    def _store(self, resource, raw):
        """Only internally constructed keys reach this write-once boundary."""
        original = materials.retain(self.products, resource, raw)
        if self.products != self.root:
            materials.retain(self.root, resource, original)
        self.resources.add(resource, original)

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
        extraction, outputs = confined.isolated_python(code, {"input.pdf": raw}, [], seconds=30)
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
    result, files = confined.isolated_python(code, inputs, ["action.json"], seconds=seconds)
    result.update(model_binding=binding(raw))
    if result["status"] == "completed" and "output-action.json" in files:
        result["action"] = {key: value for key, value in json.loads(files["output-action.json"]).items()
                            if key not in {"columns", "factors"}}
    return result, files


def algebra(raw, operation, *, seconds=30):
    """Execute a source-bound, confined finite algebra query; no model verdict."""
    code = ("import json, os, runpy\nfrom pathlib import Path\n"
            "scalars = runpy.run_path('scalars.py')\n"
            "kernel = runpy.run_path('algebra.py')\n"
            "try:\n"
            "    problem = scalars['load']('problem.json')\n"
            "    result = kernel['evaluate'](problem, scalars['constant'], " + repr(operation) + ")\n"
            "except kernel['BudgetExceeded'] as exc:\n"
            "    result = {'status':'resource_limit','reason':str(exc)}\n"
            "except kernel['Unresolved'] as exc:\n"
            "    result = {'status':'unresolved','reason':str(exc)}\n"
            "except (ValueError, KeyError, TypeError, RecursionError) as exc:\n"
            "    result = {'status':'unsupported_or_invalid','reason':str(exc)}\n"
            "result['phase_assessment'] = 'not_assessed'\n"
            "Path(os.environ['RESEARCH_OUTPUT'], 'result.json').write_text(json.dumps(result, sort_keys=True, indent=1)+'\\n')\n").encode()
    result, files = confined.isolated_python(code, {
        "problem.json": raw, "algebra.py": package_files("autotqft.backends").joinpath("operator_algebra.py").read_bytes(),
        "scalars.py": package_files("autotqft.lattice").joinpath("expressions.py").read_bytes()}, ["result.json"],
        seconds=seconds)
    if result["status"] == "completed" and "output-result.json" in files:
        result["algebra"] = json.loads(files["output-result.json"])
    return result, files
