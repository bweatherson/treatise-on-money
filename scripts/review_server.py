"""Proofreading dashboard: each page of the 1930 scans beside the text made from it.

Run from the project root:

    python3 -I scripts/review_server.py            # then open http://localhost:4322/

For each printed page you can mark the text correct or suggest a change. Marks
and suggestions are saved in review/state.json (plain JSON, fine to commit).
The server never edits the chapter files: the suggestions are applied
afterwards, by hand or by Claude.

How pages are made: each chapter file is cut at its page markers
([19]{#v1p19 .pagenum}). A page runs from its marker to the next one; the
chapter heading goes with the chapter's first page. A page's footnotes are the
definitions whose references fall on it. Where a page break falls inside a
table, the whole table goes with the page that holds most of it, and the other
page shows it greyed out for reference.

A page marked correct stores a fingerprint of its text. If the text changes
later, the page shows as "changed since checked".

Scans are extracted from the HathiTrust PDFs when first viewed and cached in
source/pages/review/, which git ignores like all page images.
"""

import glob
import hashlib
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import uuid
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import structure_v1 as S1  # noqa: E402
import structure_v2 as S2  # noqa: E402

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 4322
UI = os.path.join(ROOT, "review", "index.html")
STATE = os.path.join(ROOT, "review", "state.json")
CACHE = os.path.join(ROOT, "source", "pages", "review")
PANDOC = shutil.which("pandoc") or "/Applications/quarto/bin/tools/aarch64/pandoc"
SCAN_WIDTH = 1700

MARK = re.compile(r"\[([0-9ivxlc]+)\]\{#v([12])p([0-9ivxlc]+) \.pagenum\}")
DEF = re.compile(r"^\[\^([^\]\s]+)\]:", re.M)
FENCE = re.compile(r"^(:{3,})\s*(.*?)\s*$")
LIST_PREFIX = re.compile(r"[ \t]*(?:[-*+]|\d+[.)])?[ \t]*")


# ---------------------------------------------------------------- pages

def chapter_files():
    y = open(os.path.join(ROOT, "_quarto.yml"), encoding="utf-8").read()
    return re.findall(r"^\s*-\s+(text/\S+\.qmd)\s*$", y, re.M)


def seq_of(vol, page):
    if not page.isdigit():
        f = S1.FRONT["preface"]
        return f["seqs"][f["pages"].index(page)]
    n = int(page)
    return n + S1.SEQ_OFFSET if vol == 1 else S2.PAGE_MAP[n]


def div_stack(text, stack=()):
    """Fenced divs (:::) still open at the end of text."""
    stack = list(stack)
    for line in text.split("\n"):
        f = FENCE.match(line)
        if f:
            if f.group(2):
                stack.append(line.strip())
            elif stack:
                stack.pop()
    return stack


def table_extent(s, a):
    """Start and end of the pipe table containing the line that starts at a."""
    ta = a
    while ta > 0:
        prev = s.rfind("\n", 0, ta - 1) + 1
        if s[prev:prev + 1] != "|":
            break
        ta = prev
    tb = a
    while tb < len(s) and s[tb:tb + 1] == "|":
        nl = s.find("\n", tb)
        tb = len(s) if nl < 0 else nl + 1
    return ta, tb


def chapter_label(rel, s, body_start, body_end):
    m = re.search(r"^#\s+(.+?)\s*(?:\{[^}]*\})?\s*$", s[body_start:body_end], re.M)
    title = m.group(1) if m else os.path.basename(rel)
    n = re.search(r"ch(\d\d)\.qmd$", rel)
    return (f"Ch. {int(n.group(1))}. {title}" if n else title), title


def fingerprint(source, notes):
    return hashlib.sha1((source + "\n\0\n" + notes).encode("utf-8")).hexdigest()[:12]


class Book:
    """The chapter files cut into printed pages. Rebuilt when a file changes."""

    def __init__(self):
        self.lock = threading.Lock()
        self.sig = None

    def current(self):
        files = chapter_files()
        sig = tuple((f, os.path.getmtime(os.path.join(ROOT, f))) for f in files)
        with self.lock:
            if sig != self.sig:
                self._build(files)
                self.sig = sig
            return self.pages, self.by_key, self.texts

    def _build(self, files):
        pages, texts, warnings = [], {}, []
        for rel in files:
            s = open(os.path.join(ROOT, rel), encoding="utf-8").read()
            texts[rel] = s
            fm = re.match(r"---\n.*?\n---\n", s, re.S)
            body_start = fm.end() if fm else 0
            d = DEF.search(s, body_start)
            body_end = d.start() if d else len(s)
            chapter, title = chapter_label(rel, s, body_start, body_end)

            cuts = []        # (cut position, vol, page, context or None)
            for mk in MARK.finditer(s, body_start, body_end):
                vol, page = int(mk.group(2)), mk.group(3)
                pos = mk.start()
                a = s.rfind("\n", 0, pos) + 1
                context = None
                if s[a:a + 1] == "|":
                    # page break inside a table: the table goes with the page
                    # holding most of its rows
                    ta, tb = table_extent(s, a)
                    after_rows = s.count("\n", a, tb)
                    before_rows = s.count("\n", ta, a)
                    cut = ta if after_rows >= before_rows else tb
                    context = (ta, tb, "start" if cut == ta else "end")
                elif LIST_PREFIX.fullmatch(s[a:pos]):
                    cut = a
                else:
                    cut = pos
                if cuts and cut < cuts[-1][0]:
                    cut = pos
                cuts.append((cut, vol, page, context))

            file_pages = []
            for i, (cut, vol, page, context) in enumerate(cuts):
                start = body_start if i == 0 else cut
                end = cuts[i + 1][0] if i + 1 < len(cuts) else body_end
                file_pages.append({
                    "key": f"{vol}:{page}", "vol": vol, "page": page, "file": rel,
                    "chapter": chapter, "title": title, "start": start, "end": end,
                    "notes": [], "context": None,
                })
            # a table split across a page break is shown on the other page too
            for i, (cut, vol, page, context) in enumerate(cuts):
                if not context:
                    continue
                ta, tb, where = context
                if i == 0:
                    continue
                if where == "start":
                    # the table went to this page; the previous page shows it greyed
                    file_pages[i - 1]["context"] = {"span": (ta, tb), "owner": file_pages[i]["key"],
                                                    "pos": "after"}
                else:
                    # the table stayed on the previous page; this page shows it greyed
                    file_pages[i]["context"] = {"span": (ta, tb), "owner": file_pages[i - 1]["key"],
                                                "pos": "before"}

            # footnote definitions go with the page that references them
            starts = [m.start() for m in DEF.finditer(s, body_end)]
            for j, a in enumerate(starts):
                b = starts[j + 1] if j + 1 < len(starts) else len(s)
                label = DEF.match(s, a).group(1)
                # page bodies hold no definitions, so any match is a reference
                # (even one followed by a colon, as in "Pigou[^v1p230n2]:")
                ref = re.compile(r"\[\^" + re.escape(label) + r"\]")
                home = next((p for p in file_pages if ref.search(s, p["start"], p["end"])), None)
                if home is None:
                    lp = re.match(r"v\dp([0-9ivx]+)n", label)
                    home = next((p for p in file_pages if lp and p["page"] == lp.group(1)), None)
                    warnings.append(f"{rel}: note {label} has no reference; shown on "
                                    f"{home['key'] if home else 'no page'}")
                if home:
                    home["notes"].append((a, b))
            pages.extend(file_pages)

        by_key = {}
        for p in pages:
            if p["key"] in by_key:
                warnings.append(f"duplicate page marker {p['key']} in {p['file']}")
            by_key[p["key"]] = p
            s = texts[p["file"]]
            p["hash"] = fingerprint(page_source(p, s), page_notes(p, s))
        for i, p in enumerate(pages):
            p["prev"] = pages[i - 1]["key"] if i > 0 else None
            p["next"] = pages[i + 1]["key"] if i + 1 < len(pages) else None
        self.pages, self.by_key, self.texts = pages, by_key, texts
        n1 = sum(1 for p in pages if p["vol"] == 1)
        print(f"{len(pages)} pages (Vol. I {n1}, Vol. II {len(pages) - n1})", flush=True)
        for w in warnings:
            print("  warning:", w, flush=True)


def page_source(p, s):
    return s[p["start"]:p["end"]]


def page_notes(p, s):
    return "\n".join(s[a:b].rstrip("\n") + "\n" for a, b in p["notes"]).strip("\n")


def render_markdown(p, s, source, notes):
    """The page as standalone Markdown for pandoc: reopen any divs the page
    starts inside, close any it leaves open, and add its footnotes."""
    opened = div_stack(s[_body_start(s):p["start"]])
    left_open = div_stack(source, opened)
    md = ""
    if opened:
        md += "\n\n".join(opened) + "\n\n"
    md += source
    md += "\n\n" + "\n\n".join(":::" for _ in left_open)
    if notes:
        md += "\n\n" + notes
    return md + "\n"


def _body_start(s):
    fm = re.match(r"---\n.*?\n---\n", s, re.S)
    return fm.end() if fm else 0


_render_cache = {}


def to_html(md):
    key = hashlib.sha1(md.encode("utf-8")).hexdigest()
    if key not in _render_cache:
        src = md.replace("```{mermaid}", "```mermaid")
        r = subprocess.run([PANDOC, "-f", "markdown", "-t", "html", "--mathjax", "--wrap=none"],
                           input=src, capture_output=True, text=True, timeout=60)
        out = r.stdout if r.returncode == 0 else \
            f'<pre class="render-error">pandoc failed:\n{html.escape(r.stderr)}</pre>'
        if len(_render_cache) > 2000:
            _render_cache.clear()
        _render_cache[key] = out
    return _render_cache[key]


BOOK = Book()


def page_payload(key):
    pages, by_key, texts = BOOK.current()
    p = by_key.get(key)
    if not p:
        return None
    s = texts[p["file"]]
    source, notes = page_source(p, s), page_notes(p, s)
    ctx = None
    if p["context"]:
        a, b = p["context"]["span"]
        owner = by_key[p["context"]["owner"]]
        ctx = {"html": to_html(s[a:b]), "owner": owner["key"], "owner_page": owner["page"],
               "pos": p["context"]["pos"]}
    return {
        "key": p["key"], "vol": p["vol"], "page": p["page"], "file": p["file"],
        "chapter": p["chapter"], "hash": p["hash"], "seq": seq_of(p["vol"], p["page"]),
        "source": source, "notes": notes,
        "html": to_html(render_markdown(p, s, source, notes)),
        "context": ctx, "prev": p["prev"], "next": p["next"],
    }


# ---------------------------------------------------------------- scans

_scan_lock = threading.Lock()


def scan_file(vol, page, full):
    name = (f"p{int(page):03d}" if page.isdigit() else f"p-{page}") + ".png"
    d = os.path.join(CACHE, f"v{vol}", "full") if full else os.path.join(CACHE, f"v{vol}")
    out = os.path.join(d, name)
    if os.path.exists(out):
        return out
    with _scan_lock:
        if os.path.exists(out):
            return out
        os.makedirs(d, exist_ok=True)
        pdf = glob.glob(os.path.join(ROOT, "source", "pdf", f"v{vol}-*.pdf"))[0]
        n = seq_of(vol, page) + 1          # the PDF has a colophon page first
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(["pdfimages", "-f", str(n), "-l", str(n), "-png", pdf,
                            os.path.join(tmp, "x")], check=True)
            src = max(glob.glob(os.path.join(tmp, "x-*.png")), key=os.path.getsize)
            im = Image.open(src)
            if not full:
                im = im.convert("L")
                if im.size[0] > SCAN_WIDTH:
                    im = im.resize((SCAN_WIDTH, round(im.size[1] * SCAN_WIDTH / im.size[0])),
                                   Image.LANCZOS)
            im.save(out + ".tmp", "PNG")
            os.replace(out + ".tmp", out)
    return out


# ---------------------------------------------------------------- state

_state_lock = threading.Lock()


def load_state():
    try:
        with open(STATE, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {"pages": {}, "suggestions": []}


def save_state(st):
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    with open(STATE + ".tmp", "w", encoding="utf-8") as f:
        json.dump(st, f, indent=1, ensure_ascii=False)
        f.write("\n")
    os.replace(STATE + ".tmp", STATE)


def now():
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


# ---------------------------------------------------------------- server

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def _host_ok(self):
        host = (self.headers.get("Host") or "").rsplit(":", 1)[0]
        return host in ("localhost", "127.0.0.1", "[::1]")

    def _send(self, body, ctype, code=200, cache=False):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "max-age=86400" if cache else "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _json(self, obj, code=200):
        self._send(json.dumps(obj, ensure_ascii=False).encode("utf-8"),
                   "application/json; charset=utf-8", code)

    def _file(self, path, ctype, cache=False):
        with open(path, "rb") as f:
            self._send(f.read(), ctype, cache=cache)

    def do_GET(self):
        if not self._host_ok():
            return self.send_error(403)
        u = urlparse(self.path)
        q = parse_qs(u.query)
        try:
            if u.path in ("/", "/index.html"):
                return self._file(UI, "text/html; charset=utf-8")
            if u.path == "/styles.css":
                return self._file(os.path.join(ROOT, "styles.css"), "text/css; charset=utf-8")
            if u.path == "/api/pages":
                pages, _, _ = BOOK.current()
                with _state_lock:
                    st = load_state()
                return self._json({
                    "pages": [{k: p[k] for k in ("key", "vol", "page", "file", "chapter", "hash")}
                              for p in pages],
                    "state": st})
            if u.path == "/api/page":
                payload = page_payload((q.get("key") or [""])[0])
                return self._json(payload) if payload else self._json({"error": "no such page"}, 404)
            m = re.fullmatch(r"/scan/([12])/([0-9ivx]+)\.png", u.path)
            if m:
                vol, page = int(m.group(1)), m.group(2)
                _, by_key, _ = BOOK.current()
                if f"{vol}:{page}" not in by_key:
                    return self.send_error(404)
                return self._file(scan_file(vol, page, "full" in q), "image/png", cache=True)
        except Exception as e:  # report, don't crash the server
            return self._json({"error": f"{type(e).__name__}: {e}"}, 500)
        self.send_error(404)

    def do_POST(self):
        # a custom header can't be sent cross-site without a CORS preflight,
        # which this server never grants
        if not self._host_ok() or self.headers.get("X-Review") != "1":
            return self.send_error(403)
        n = int(self.headers.get("Content-Length") or 0)
        if n > 2_000_000:
            return self.send_error(413)
        try:
            data = json.loads(self.rfile.read(n) or b"{}")
        except ValueError:
            return self._json({"error": "bad JSON"}, 400)
        u = urlparse(self.path)
        pages, by_key, texts = BOOK.current()
        p = by_key.get(data.get("key", ""))

        if u.path == "/api/preview":
            if not p:
                return self._json({"error": "no such page"}, 404)
            s = texts[p["file"]]
            md = render_markdown(p, s, str(data.get("source", "")), str(data.get("notes", "")).strip("\n"))
            return self._json({"html": to_html(md)})

        with _state_lock:
            st = load_state()
            if u.path == "/api/mark":
                if not p:
                    return self._json({"error": "no such page"}, 404)
                if data.get("status") == "correct":
                    st["pages"][p["key"]] = {"status": "correct", "hash": p["hash"], "at": now()}
                else:
                    st["pages"].pop(p["key"], None)
            elif u.path == "/api/suggest":
                if not p:
                    return self._json({"error": "no such page"}, 404)
                s = texts[p["file"]]
                orig_source, orig_notes = page_source(p, s), page_notes(p, s)
                comment = str(data.get("comment", "")).strip()
                source = str(data.get("source", orig_source))
                notes = str(data.get("notes", orig_notes)).strip("\n")
                text_changed = source != orig_source
                notes_changed = notes != orig_notes
                if not (comment or text_changed or notes_changed):
                    return self._json({"error": "Nothing to save: add a comment or change the text."}, 400)
                sug = {"id": uuid.uuid4().hex[:8], "key": p["key"], "vol": p["vol"],
                       "page": p["page"], "file": p["file"], "status": "open", "at": now(),
                       "comment": comment, "hash": p["hash"]}
                if text_changed:
                    sug["original"], sug["proposed"] = orig_source, source
                if notes_changed:
                    sug["original_notes"], sug["proposed_notes"] = orig_notes, notes
                st["suggestions"].append(sug)
            elif u.path == "/api/withdraw":
                st["suggestions"] = [x for x in st["suggestions"]
                                     if not (x["id"] == data.get("id") and x["status"] == "open")]
            else:
                return self.send_error(404)
            save_state(st)
        return self._json({"state": st})


def main():
    pages, _, _ = BOOK.current()
    srv = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    print(f"Review dashboard: http://localhost:{PORT}/  (state in {os.path.relpath(STATE, ROOT)})",
          flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
