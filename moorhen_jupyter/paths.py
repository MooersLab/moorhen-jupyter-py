"""Where the wrapper page and the Moorhen assets live.

The wrapper page (index.html) ships inside this package. The Moorhen assets are a 48 MB
download, so they are kept in one shared folder that every Python environment on the
computer can use: <jupyter data dir>/moorhen_jupyter/<moorhen version>/.
Assets found inside the package folder (the layout of version 0.1.0) are used too.
"""
import os
from pathlib import Path

from ._version import MOORHEN_VERSION

SITE = Path(__file__).resolve().parent / "site"


def shared_assets_dir():
    """Folder that fetch_assets writes to. Override with MOORHEN_JUPYTER_ASSETS."""
    override = os.environ.get("MOORHEN_JUPYTER_ASSETS")
    if override:
        return Path(override).expanduser()
    try:
        from jupyter_core.paths import jupyter_data_dir

        base = Path(jupyter_data_dir())
    except Exception:  # jupyter_core is missing: fall back to a folder in the home directory
        base = Path.home() / ".moorhen_jupyter"
    return base / "moorhen_jupyter" / MOORHEN_VERSION


def roots():
    """Folders searched, in order, for a file of the Moorhen site."""
    return [SITE, shared_assets_dir()]


def assets_present():
    return any((root / "moorhen.js").is_file() for root in roots())


def resolve(relative):
    """Return the file for a URL path such as 'MoorhenAssets/wasm/moorhen.js', or None.

    The result is always inside one of the roots, whatever the path contains.
    """
    relative = relative.lstrip("/") or "index.html"
    for root in roots():
        root = root.resolve()
        candidate = (root / relative).resolve()
        if (candidate == root or root in candidate.parents) and candidate.is_file():
            return candidate
    return None


MISSING_ASSETS = "The Moorhen assets are missing. Run this once:  python -m moorhen_jupyter.fetch_assets"
ISOLATION_HEADERS = {
    # These two make a top-level page cross-origin isolated (all browsers).
    "Cross-Origin-Opener-Policy": "same-origin",
    "Cross-Origin-Embedder-Policy": "require-corp",
    # Chromium only: isolates this page even inside a Jupyter page that is not isolated.
    "Document-Isolation-Policy": "isolate-and-require-corp",
}
MIME_TYPES = {".js": "text/javascript", ".mjs": "text/javascript", ".wasm": "application/wasm",
              ".html": "text/html; charset=utf-8", ".css": "text/css", ".json": "application/json",
              ".png": "image/png", ".svg": "image/svg+xml", ".gz": "application/gzip"}
