"""Jupyter Server extension that serves the Moorhen wrapper page at <base_url>moorhen/.

Because the page then comes from the Jupyter server itself, it works through JupyterHub
and when the browser is on a different computer from the kernel. Requests need the
same login as the rest of Jupyter.
"""
import json

from jupyter_server.base.handlers import JupyterHandler
from jupyter_server.utils import url_path_join
from tornado import web

from . import paths
from ._version import MOORHEN_VERSION, __version__


class PingHandler(JupyterHandler):
    @web.authenticated
    def get(self):
        self.set_header("Content-Type", "application/json")
        self.finish(json.dumps({"version": __version__, "moorhen": MOORHEN_VERSION,
                                "assets": paths.assets_present()}))


class SiteHandler(JupyterHandler):
    """Serves files of the Moorhen site with the cross-origin isolation headers."""

    @web.authenticated
    def get(self, relative):
        found = paths.resolve(relative)
        if found is None:
            message = paths.MISSING_ASSETS if not paths.assets_present() else "File not found"
            raise web.HTTPError(404, message)
        for name, value in paths.ISOLATION_HEADERS.items():
            self.set_header(name, value)
        self.set_header("Cross-Origin-Resource-Policy", "same-origin")
        self.set_header("Cache-Control", "no-cache")
        self.set_header("Content-Type", paths.MIME_TYPES.get(found.suffix.lower(), "application/octet-stream"))
        # The page needs scripts, WebAssembly and workers, which Jupyter's default policy for files forbids.
        self.set_header("Content-Security-Policy", "frame-ancestors 'self'")
        self.finish(found.read_bytes())


def _load_jupyter_server_extension(server_app):
    web_app = server_app.web_app
    base = url_path_join(web_app.settings["base_url"], "moorhen")
    web_app.add_handlers(".*$", [
        (url_path_join(base, "ping"), PingHandler),
        (base + r"/(.*)", SiteHandler),
    ])
    server_app.log.info("moorhen_jupyter: serving Moorhen at %s/", base)
