"""Local web server and notebook helpers for the Moorhen wrapper page.

URL layout of the server:
    /            the wrapper page (site/index.html) and the Moorhen assets
    /data/...    files from the data folder (models, maps, MTZ files), read only
"""
import functools
import threading
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import quote, unquote, urlencode

from . import paths

_server = None  # the one server that show() starts and reuses


class MoorhenHandler(SimpleHTTPRequestHandler):
    """Static file handler that adds the headers Moorhen needs."""

    data_dir = None
    isolate = True
    document_isolation = True
    extensions_map = {
        **SimpleHTTPRequestHandler.extensions_map,
        ".js": "text/javascript",
        ".mjs": "text/javascript",
        ".wasm": "application/wasm",
    }

    def translate_path(self, path):
        clean = unquote(path.split("?", 1)[0].split("#", 1)[0])
        if clean.startswith("/data/") and self.data_dir is not None:
            self.directory = str(self.data_dir)
            return super().translate_path(path.split("?", 1)[0][len("/data"):])
        found = paths.resolve(clean)
        return str(found) if found else str(paths.SITE / "__not_found__")

    def list_directory(self, path):
        self.send_error(HTTPStatus.NOT_FOUND, "Directory listing is disabled")
        return None

    def end_headers(self):
        if self.isolate:
            for name, value in paths.ISOLATION_HEADERS.items():
                if name != "Document-Isolation-Policy" or self.document_isolation:
                    self.send_header(name, value)
        # Lets an isolated Jupyter page on another port embed this page.
        self.send_header("Cross-Origin-Resource-Policy", "cross-origin")
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def log_message(self, format, *args):  # keep the notebook output quiet
        pass


def start_server(data_dir=".", port=0, isolate=True, document_isolation=True, host="127.0.0.1"):
    """Start the server in a background thread and return it.

    port=0 picks a free port. The chosen port is server.server_address[1].
    """
    global _server
    if not paths.assets_present():
        raise FileNotFoundError(paths.MISSING_ASSETS)
    stop_server()
    handler = type(
        "Handler",
        (MoorhenHandler,),
        {"data_dir": Path(data_dir).resolve(), "isolate": isolate, "document_isolation": document_isolation},
    )
    _server = ThreadingHTTPServer((host, port), functools.partial(handler, directory=str(paths.SITE)))
    _server.daemon_threads = True
    threading.Thread(target=_server.serve_forever, daemon=True).start()
    return _server


def _server_or_none():
    return _server


def stop_server():
    """Stop the server that start_server() or show() started."""
    global _server
    if _server is not None:
        _server.shutdown()
        _server.server_close()
        _server = None


def view_query(style=None, scene=None, slab=None, viewonly=False):
    """Query pairs for the display options shared by moorhen_url() and MoorhenView."""
    query = []
    if style:
        if style not in ("bonds", "ribbons"):
            raise ValueError('style must be "bonds" or "ribbons"')
        query.append(("style", style))
    if scene:
        if scene not in ("model-building", "general"):
            raise ValueError('scene must be "model-building" or "general"')
        query.append(("scene", scene))
    if slab:
        query.append(("slab", str(float(slab))))
    if viewonly:
        query.append(("viewonly", "1"))
    return query


def moorhen_url(model=None, map=None, diffmap=None, mtz=None, centre=None, tutorial=None,
                viewonly=False, style=None, scene=None, slab=None, f=None, phi=None, df=None, dphi=None):
    """Return the URL of the wrapper page. Starts the server if it is not running.

    model, map, diffmap, mtz : a file name or a list of file names, relative to the data folder.
    f, phi, df, dphi         : MTZ column labels (defaults FWT, PHWT, DELFWT, PHDELWT; df="none" skips the difference map).
    centre                   : "CHAIN/RESNUM" or "CHAIN/RESNUM/ATOM".
    tutorial                 : 1 to 4, a data set that ships with Moorhen.
    style                    : "bonds" or "ribbons", how models are drawn when loaded.
    scene                    : "model-building" (bonds with a clipping slab that follows the zoom) or "general".
    slab                     : thickness of the clipping slab in angstroms, centred on the view centre.
    """
    server = _server or start_server()
    host, port = server.server_address[:2]

    def as_list(value):
        return [] if value is None else [value] if isinstance(value, (str, Path)) else list(value)

    query = []
    for key, values in (("model", model), ("map", map), ("diffmap", diffmap), ("mtz", mtz)):
        query += [(key, "/data/" + quote(str(v))) for v in as_list(values)]
    if tutorial:
        query.append(("tutorial", str(tutorial)))
    if centre:
        query.append(("centre", centre))
    query += view_query(style=style, scene=scene, slab=slab, viewonly=viewonly)
    query += [(k, v) for k, v in (("f", f), ("phi", phi), ("df", df), ("dphi", dphi)) if v]
    return f"http://{host}:{port}/index.html" + ("?" + urlencode(query) if query else "")


def show(width="100%", height=650, **kwargs):
    """Display Moorhen in a notebook cell. Keyword arguments are those of moorhen_url().

    This is the simple iframe display. Use MoorhenView to send commands to the viewer
    from Python and to read rebuilt coordinates back.
    """
    from IPython.display import IFrame

    return IFrame(moorhen_url(**kwargs), width=width, height=height,
                  extras=['allow="cross-origin-isolated; fullscreen"'])
