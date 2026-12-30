"""MoorhenView: a Moorhen viewer in a notebook cell with a Python interface.

    import moorhen_jupyter as mj

    view = mj.MoorhenView(scene="model-building")
    view.load_model("refine_001.pdb")
    view.load_mtz("refine_001.mtz", f="2FOFCWT", phi="PH2FOFCWT", df="FOFCWT", dphi="PHFOFCWT")
    view.centre_on("A/42")
    view                                  # display it

    # ...rebuild the model with the mouse, then in a later cell:
    view.save_model("rebuilt_001.pdb")

Files are read by the kernel and sent to the browser through the widget channel, so the
viewer also works when the browser and the kernel are on different computers.

Commands are queued and run in order once the viewer is on screen. The kernel can only hear
from the browser between cells, so commands are sent, and results such as a saved file
appear, after the current cell has finished.
"""
import itertools
from pathlib import Path
from urllib.parse import urlencode

import anywidget
import traitlets

from . import paths
from .server import _server_or_none, start_server, view_query

MAX_FILE_BYTES = 200 * 1024 * 1024


class MoorhenView(anywidget.AnyWidget):
    _esm = Path(__file__).parent / "static" / "widget.js"

    height = traitlets.Int(650).tag(sync=True)
    query = traitlets.Unicode("").tag(sync=True)
    local_url = traitlets.Unicode("").tag(sync=True)
    status = traitlets.Unicode("").tag(sync=True)
    ready = traitlets.Bool(False)
    loaded = traitlets.List(help="Models and maps in the viewer, in load order.")
    last_model = traitlets.Unicode("", help="Text of the model most recently fetched with get_model().")

    def __init__(self, height=650, style=None, scene=None, slab=None, viewonly=False, **kwargs):
        """Create a viewer. Display it by putting the object on the last line of a cell.

        style  : "bonds" or "ribbons", how models are drawn when loaded.
        scene  : "model-building" (bonds with a clipping slab that follows the zoom) or "general".
        slab   : thickness of the clipping slab in angstroms.
        """
        super().__init__(height=height, **kwargs)
        self.query = urlencode(view_query(style=style, scene=scene, slab=slab, viewonly=viewonly))
        self._ids = itertools.count(1)
        self._callbacks = {}
        self._queue = []      # commands waiting for the viewer to be ready
        self._log = []        # commands that built the current scene
        self._views = set()   # views of this widget that have reported ready
        self.on_msg(self._handle_message)
        # The kernel's own server is the fallback page source when Jupyter has no server extension.
        if paths.assets_present():
            server = _server_or_none() or start_server()
            host, port = server.server_address[:2]
            self.local_url = f"http://{host}:{port}/index.html"

    # ---- loading -------------------------------------------------------------------------
    def load_model(self, path):
        """Load coordinates (.pdb, .ent, .cif, .mmcif)."""
        return self._load(path, "model")

    def load_mtz(self, path, f="FWT", phi="PHWT", df="DELFWT", dphi="PHDELWT"):
        """Load a 2mFo-DFc map and a difference map from MTZ map coefficients. df="none" skips the second."""
        return self._load(path, "mtz", columns={"f": f, "phi": phi, "df": df, "dphi": dphi})

    def load_map(self, path, diff=False):
        """Load a CCP4 or MRC map. diff=True marks it as a difference map."""
        return self._load(path, "diffmap" if diff else "map")

    def _load(self, path, kind, **extra):
        path = Path(path).expanduser()
        size = path.stat().st_size          # raises FileNotFoundError for a missing file
        if size > MAX_FILE_BYTES:
            raise ValueError(f"{path.name} is {size / 1e6:.0f} MB. Cut the map to a smaller box first, "
                             "for example with gemmi, or use show() with a file name.")
        entry = {"kind": kind, "filename": path.name, "buffer": 0, **extra}
        self._command("load", {"files": [entry]}, buffers=[path.read_bytes()],
                   on_reply=lambda result: self._loaded(result))

    def _loaded(self, result):
        self.loaded = self.loaded + list(result or [])
        self.status = f"Loaded {', '.join(item['fileName'] for item in result) or 'nothing'}."

    # ---- view ----------------------------------------------------------------------------
    def centre_on(self, target):
        """Centre the view on "CHAIN/RESNUM" or "CHAIN/RESNUM/ATOM", for example "A/126/CB"."""
        self._command("centre", {"target": str(target)})

    def set_slab(self, thickness):
        """Set the thickness of the clipping slab in angstroms."""
        self._command("slab", {"thickness": float(thickness)})

    # ---- reading the model back ------------------------------------------------------------
    def save_model(self, path, index=-1):
        """Write the current coordinates of a model to a file in the kernel's file system.

        The format follows the extension: .pdb and .ent give PDB, anything else gives mmCIF.
        index picks the model in load order (default: the most recent one).
        The file is written when the browser replies, which is after this cell finishes.
        """
        path = Path(path).expanduser()
        fmt = "pdb" if path.suffix.lower() in (".pdb", ".ent") else "mmcif"

        def write(result):
            path.write_text(result["text"])
            self.last_model = result["text"]
            self.status = f"Saved {result['fileName']} to {path} ({len(result['text'].splitlines())} lines)."

        self._command("get_model", {"index": index, "format": fmt}, on_reply=write)

    def get_model(self, callback=None, index=-1, format="pdb"):
        """Fetch the current coordinates as text.

        The text is passed to callback(text) and stored in view.last_model. Read view.last_model
        in a later cell, not in the cell that calls get_model().
        """
        def keep(result):
            self.last_model = result["text"]
            self.status = f"Fetched {result['fileName']} ({len(result['text'].splitlines())} lines)."
            if callback:
                callback(result["text"])

        self._command("get_model", {"index": index, "format": format}, on_reply=keep)

    # ---- plumbing ------------------------------------------------------------------------
    def _command(self, cmd, args, buffers=None, on_reply=None):
        """Queue a command. It is sent once the viewer in the browser says that it is ready."""
        entry = {"cmd": cmd, "args": args, "buffers": buffers, "on_reply": on_reply}
        if self.ready:
            self._transmit(entry)
        else:
            self._queue.append(entry)

    def _transmit(self, entry, view=None):
        """Send one command. With view set, it is a replay for that one new view of the widget."""
        message_id = next(self._ids)
        message = {"id": message_id, "cmd": entry["cmd"], "args": entry["args"]}
        if view:
            message["view"] = view
        else:
            if entry["on_reply"]:
                self._callbacks[message_id] = entry["on_reply"]
            if entry["cmd"] in ("load", "centre", "slab"):
                self._log.append(entry)      # replayed when the widget is displayed again
        self.send(message, buffers=entry["buffers"])

    def _handle_message(self, _widget, content, _buffers):
        if content.get("event") == "ready":
            view = content.get("view")
            if view in self._views:
                return
            self._views.add(view)
            # A new view is a fresh viewer (the widget was displayed again or the page was reloaded).
            # Give it the models, maps and view centre that were sent before.
            for entry in list(self._log):
                self._transmit(entry, view=view)
            self.ready = True
            queue, self._queue = self._queue, []
            for entry in queue:
                self._transmit(entry)
            return
        if content.get("event") == "failed":
            self.status = f"Moorhen failed to start: {content.get('error')}"
            return
        callback = self._callbacks.pop(content.get("id"), None)
        if content.get("ok") is False:
            self.status = f"Error: {content.get('error')}"
        elif callback:
            callback(content.get("result"))
