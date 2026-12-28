"""The app on this computer. python app.py, then open http://localhost:8600

What reads the pages:  PATRAM_URL=http://...  a Patram server   |   PATRAM_LOCAL=1  Patram on this machine's GPU   |   PATRAM_STANDIN=1  the answer key, for testing
With none of these the app still works: the clerk types the facts in, and the sample families open from saved readings."""
import base64, io, json, os, tempfile, time, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from PIL import Image
from poora_haq import extract as X
ROOT = Path(__file__).parent; WEB = (ROOT / "web").resolve(); E = os.environ.get; LIMIT, PAGES = 80_000_000, 12
TYPE = {".html": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8", ".js": "text/javascript; charset=utf-8", ".mjs": "text/javascript; charset=utf-8", ".json": "application/json", ".jpg": "image/jpeg", ".png": "image/png", ".svg": "image/svg+xml", ".woff2": "font/woff2", ".webmanifest": "application/manifest+json"}
rd = None
if E("PATRAM_STANDIN"): from poora_haq.standin import StandIn; rd = StandIn(float(E("PATRAM_DELAY", ".12")))
elif E("PATRAM_URL") or E("PATRAM_LOCAL"):
    from poora_haq.reader import Reader
    class Private(Reader):                                # a family's papers: nothing is saved to disk
        def ask(self, images, prompt, max_tokens=1500): return (self._http if self.url else self._local)([i if isinstance(i, bytes) else Path(i).read_bytes() for i in images], prompt, max_tokens)[0]
    rd = Private(cache=tempfile.mkdtemp())

def status():
    if not rd: return dict(ready=False)
    if getattr(rd, "url", None):
        try: urllib.request.urlopen(rd.url.rstrip("/") + "/v1/models", timeout=2)
        except Exception: return dict(ready=False, reason="Patram's address is set, but it is not answering.")
    return dict(ready=True, by=rd.tag, name=getattr(rd, "name", "Patram 1.5"), standin=rd.tag == "answer key")

class Server(ThreadingHTTPServer): request_queue_size = 64     # several phones can load the app at the same moment
class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def out(self, b, t="application/json", c=200):
        b = b if isinstance(b, bytes) else json.dumps(b, default=str, ensure_ascii=False).encode(); self.send_response(c); self.send_header("Content-Type", t); self.send_header("Content-Length", str(len(b))); self.send_header("Cache-Control", "no-cache"); self.send_header("X-Content-Type-Options", "nosniff"); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        p = self.path.split("?")[0].lstrip("/") or "index.html"
        if p == "api/status": return self.out(status())
        f = (WEB / p).resolve()
        if WEB not in f.parents or not f.is_file() or any(x.startswith(".") for x in f.relative_to(WEB).parts): return self.out({"error": "not found"}, c=404)
        self.out(f.read_bytes(), TYPE.get(f.suffix, "application/octet-stream"))
    def do_POST(self):
        """Streams one line of JSON for each thing learned, so the clerk sees every page as it is read."""
        host, origin = self.headers.get("Host", ""), self.headers.get("Origin")
        if self.path != "/api/read": return self.out({"error": "not found"}, c=404)
        if origin and origin.split("//")[-1] != host: return self.out({"error": "This request came from another site."}, c=403)
        if not rd: return self.out({"error": "Patram is not connected."}, c=503)
        n = int(self.headers.get("Content-Length") or 0)
        if not 0 < n <= LIMIT: return self.out({"error": "These photos are too large. Send 80 MB or less."}, c=413)
        try: files = [base64.b64decode(b.split(",")[-1], validate=True) for b in json.loads(self.rfile.read(n))["files"]]; assert 0 < len(files) <= PAGES
        except Exception: return self.out({"error": f"Send between 1 and {PAGES} photos."}, c=400)
        for i, b in enumerate(files):
            try: Image.open(io.BytesIO(b)).verify()
            except Exception: return self.out({"error": f"Photo {i + 1} is not a picture this desk can open."}, c=400)
        self.send_response(200); self.send_header("Content-Type", "application/x-ndjson"); self.send_header("Cache-Control", "no-store"); self.send_header("X-Accel-Buffering", "no"); self.end_headers(); t = time.time()
        def tell(**k): self.wfile.write((json.dumps(k, default=str, ensure_ascii=False) + "\n").encode()); self.wfile.flush()
        try:
            with tempfile.TemporaryDirectory() as d:      # deleted as soon as the reading ends
                ps = []
                for i, b in enumerate(files): q = Path(d) / f"page_{i+1}.jpg"; q.write_bytes(b); ps.append(str(q))
                f = X.read_bundle(rd, ps, tell=tell); tell(step="done", facts=f, by=rd.tag, seconds=round(time.time() - t, 1))
        except (BrokenPipeError, ConnectionError): pass
        except Exception as e: tell(step="error", error=f"{type(e).__name__}: {e}"[:300])
if __name__ == "__main__":
    port = int(E("PORT", 8600)); print(f"http://localhost:{port}   reading: {rd.tag if rd else 'not connected'}", flush=True); Server((E("HOST", "127.0.0.1"), port), H).serve_forever()
