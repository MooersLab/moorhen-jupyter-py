"""Show the Moorhen molecular graphics program inside a Jupyter notebook.

Quick start in a notebook:

    import moorhen_jupyter as mj

    view = mj.MoorhenView(scene="model-building")   # interactive viewer with a Python interface
    view.load_model("model.pdb")
    view.load_mtz("model.mtz")
    view

    mj.show(tutorial=1)                             # simple display without the Python interface
"""
from ._version import __version__
from .server import moorhen_url, show, start_server, stop_server

__all__ = ["MoorhenView", "moorhen_url", "show", "start_server", "stop_server", "tutorial_files", "__version__"]


def tutorial_files(number=1):
    """Return the paths (model, mtz) of a tutorial data set that ships with Moorhen (1 to 4)."""
    from . import paths

    base = "MoorhenAssets/tutorials/moorhen-tutorial-"
    model = paths.resolve(f"{base}structure-number-{number}.ent")
    mtz = paths.resolve(f"{base}map-number-{number}.mtz")
    if model is None or mtz is None:
        raise FileNotFoundError(paths.MISSING_ASSETS if not paths.assets_present()
                                else f"There is no tutorial data set number {number}.")
    return model, mtz


def __getattr__(name):
    # MoorhenView needs anywidget. Import it on first use so that show() works without it.
    if name == "MoorhenView":
        from .widget import MoorhenView

        return MoorhenView
    raise AttributeError(name)


def _jupyter_server_extension_points():
    return [{"module": "moorhen_jupyter.serverextension"}]


def _jupyter_labextension_paths():
    return [{"src": "labextension", "dest": "moorhen-jupyter"}]
