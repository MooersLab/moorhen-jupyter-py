![Version](https://img.shields.io/static/v1?label=moorhen-jupyter-py&message=0.2.0&color=brightcolor)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)
[![Images: CC BY 4.0](https://img.shields.io/badge/Images-CC_BY_4.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)
[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/)

# moorhen-jupyter-py

Display [Moorhen](https://moorhen.org), the WebAssembly build of Coot, inside
JupyterLab. You get an interactive view of an atomic model with its electron
density maps next to your crystallographic computing code. You can rotate,
recontour, recentre, and rebuild the model, then save the rebuilt coordinates
from Python for the next refinement step. The package is for crystallographers
and cryo-EM users who do their computing in Jupyter.

![JupyterLab notebook cell that shows a protein model with a blue 2mFo-DFc map and a green and red difference map in the Moorhen viewer](images/notebook-screenshot.png)

## Features

- Shows a model and its maps in a notebook cell with a few lines of Python.
- Sends models and maps from the kernel to the viewer, so it also works on a
  remote Jupyter server.
- Saves rebuilt coordinates from the viewer to a file with one Python call.
- Reads PDB and mmCIF coordinates, MTZ map coefficients with column labels
  that you choose, and CCP4 or MRC maps.
- Offers a model-building scene that draws bonds inside a thin slab of
  density.
- Adds **Open in Moorhen** to the JupyterLab file browser and a Moorhen card
  to the launcher.
- Needs no Jupyter configuration in Chrome, Edge, or Brave.
- Downloads Moorhen from the npm registry with a checksum test and without
  Node.js. No data leave your machine.

![Diagram of the MoorhenView object in the kernel that exchanges files and commands with a widget in the browser, which talks to the Moorhen page served by the Jupyter server extension](images/architecture.svg)

## Prerequisites

- Python 3.9 or newer.
- JupyterLab 4 or Jupyter Notebook 7.
- A Chromium browser (Chrome, Edge, or Brave) for the simplest setup.
  Safari and Firefox need one change to the Jupyter configuration. See
  [Configuration](#configuration).
- An internet connection for the one-time download of Moorhen (48 MB).

## Installation

The package is not on PyPI or conda-forge yet. Install it from a clone of
this repository. The Python package is named `moorhen_jupyter`.

The package has two parts, and each part must be in the right environment.

| Part | What it does | Where it must be installed |
|:-----|:-------------|:---------------------------|
| Python module | `MoorhenView` and `show()` in a notebook | The environment of the notebook kernel |
| JupyterLab and server extensions | **Open in Moorhen**, the launcher card, and the viewer on a remote server | The environment that runs `jupyter lab` |

If you run JupyterLab from the same environment as the kernel, one
installation covers both parts.

### Option 1: Install in a venv environment

```bash
git clone https://github.com/MooersLab/moorhen-jupyter-py.git
cd moorhen-jupyter-py
python3 -m venv ~/venvs/moorhen-jupyter
source ~/venvs/moorhen-jupyter/bin/activate
pip install --upgrade pip
pip install ipykernel .
python -m moorhen_jupyter.fetch_assets
```

### Option 2: Install in a conda environment

```bash
git clone https://github.com/MooersLab/moorhen-jupyter-py.git
cd moorhen-jupyter-py
conda create -n moorhen-jupyter python=3.12 ipykernel
conda activate moorhen-jupyter
pip install .
python -m moorhen_jupyter.fetch_assets
```

The last command in each option downloads Moorhen 1.2.2 from the npm
registry into a shared folder in your Jupyter data directory. You run it
once per computer. Every Python environment on the computer uses the same
copy.

### Create the Jupyter kernel

Run this command while the environment from Option 1 or Option 2 is active.
It registers the environment as a kernel that JupyterLab can find.

```bash
python -m ipykernel install --user --name moorhen-jupyter --display-name "Python (moorhen-jupyter)"
```

Confirm that the kernel is listed.

```bash
jupyter kernelspec list
```

### Install the JupyterLab extensions

Skip this step if you start JupyterLab from the environment that you made
above. Otherwise, install the package into the environment that runs
JupyterLab. Activate that environment, or use the full path of its Python.

```bash
cd moorhen-jupyter-py
python -m pip install .
```

Restart JupyterLab, then confirm that both extensions are enabled.

```bash
jupyter labextension list
jupyter server extension list
```

The extensions are optional. Without them, `MoorhenView` and `show()` still
work when the browser and the kernel are on the same computer.

### Select the kernel

1. Start or reload JupyterLab.
2. Open `examples/moorhen_demo.ipynb`.
3. Click the kernel name at the top right of the notebook.
4. Select **Python (moorhen-jupyter)**.

A `ModuleNotFoundError: No module named 'moorhen_jupyter'` means that the
notebook is running a different kernel.

### Update or remove the installation

After `git pull`, run `pip install .` again in each environment. To remove
the kernel, run `jupyter kernelspec uninstall moorhen-jupyter`. To remove
the package, run `pip uninstall moorhen-jupyter`.

## Usage

### Viewer with a Python interface

Run these lines in a notebook that uses the **Python (moorhen-jupyter)**
kernel.

```python
import moorhen_jupyter as mj

view = mj.MoorhenView(scene="model-building")
view.load_model("refine_001.pdb")
view.load_mtz("refine_001.mtz",
              f="2FOFCWT", phi="PH2FOFCWT", df="FOFCWT", dphi="PHFOFCWT")
view.centre_on("A/42")
view
```

The column labels above are those of phenix.refine. The defaults are
`FWT`, `PHWT`, `DELFWT`, and `PHDELWT`. For CCP4 maps, use
`view.load_map("2fofc.ccp4")` and `view.load_map("fofc.ccp4", diff=True)`.

Drag with the left mouse button to rotate the model and its maps.

<img src="images/demo-rotate.gif" alt="A mouse drag rotates a protein model and its electron density maps inside a JupyterLab notebook cell" width="700">

Turn the scroll wheel to zoom. Hold the Control key while you turn the wheel
to change the contour level of the active map.

<img src="images/demo-zoom.gif" alt="The scroll wheel zooms the view of a model and its electron density map in and out inside a JupyterLab notebook cell" width="700">

Rebuild the model in the cell. In this example, arginine 126 of the tutorial
model has no side chain beyond the beta carbon. Right-click an atom of the
residue, click **Mutate residue**, select ARG, and click **OK**. Moorhen
builds the side chain into the density.

<img src="images/demo-mutate.gif" alt="A right-click on arginine 126 opens the Moorhen tool menu, the Mutate residue tool is set to ARG, and the missing side chain appears in the electron density" width="700">

Save the rebuilt coordinates in a later cell. The extension of the file name
sets the format, `.pdb` for PDB and anything else for mmCIF.

```python
view.save_model("rebuilt_001.pdb")
```

The kernel can only hear from the browser between cells. A file is therefore
written when the cell that calls `save_model()` has finished, and you use the
file in the next cell. The line under the viewer reports each load and save.

### Simple display

`show()` displays the viewer without the Python interface. The file names
are relative to the folder of the notebook unless you set another folder
with `mj.start_server(data_dir=...)`.

```python
import moorhen_jupyter as mj

mj.show(tutorial=1, centre="A/126/CB", scene="model-building")
mj.show(model="model.pdb", map="2fofc.ccp4", diffmap="fofc.ccp4")
```

### JupyterLab file browser and launcher

Select a model and its MTZ or map files in the file browser, right-click,
and choose **Open in Moorhen**. The files open together in a panel that you
can dock beside a notebook. The **Moorhen** card in the launcher opens an
empty viewer.

![JupyterLab with a Moorhen panel in the main work area that shows a model and its maps opened from the file browser](images/lab-panel.png)

### Separate browser tab or shell

Open the viewer in its own browser tab. This works in every browser.

```python
print(mj.moorhen_url(tutorial=1))
```

Run the viewer from a shell without a notebook.

```bash
python -m moorhen_jupyter --data /path/to/refinement --port 8765
```

## Configuration

### `MoorhenView`

| Call | Description |
|:-----|:------------|
| `MoorhenView(height=650, style=None, scene=None, slab=None, viewonly=False)` | Create a viewer. See the display options below |
| `view.load_model(path)` | Load coordinates (`.pdb`, `.ent`, `.cif`, `.mmcif`) |
| `view.load_mtz(path, f, phi, df, dphi)` | Load a 2mFo-DFc map and a difference map. `df="none"` skips the second |
| `view.load_map(path, diff=False)` | Load a CCP4 or MRC map |
| `view.centre_on("A/126/CB")` | Centre on a residue or an atom |
| `view.set_slab(10)` | Set the thickness of the clipping slab in angstroms |
| `view.save_model(path, index=-1)` | Write the current coordinates of a model to a file |
| `view.get_model(callback=None)` | Fetch the coordinates as text into `view.last_model` |
| `view.loaded` | List of the models and maps in the viewer |

### Display options of `MoorhenView`, `show()`, and `moorhen_url()`

| Argument   | Description                                               | Default   |
|:-----------|:----------------------------------------------------------|:----------|
| `scene`    | `"model-building"` draws bonds inside a slab that follows the zoom. `"general"` is the Moorhen overview | `"general"` |
| `style`    | How models are drawn when loaded, `"bonds"` or `"ribbons"` | Set by the scene |
| `slab`     | Thickness of the clipping slab in angstroms               | Set by the scene |
| `viewonly` | Hide the editing menus                                    | `False`   |
| `height`   | Height of the viewer in the cell in pixels                | `650`     |

### File arguments of `show()` and `moorhen_url()`

| Argument   | Description                                               | Default   |
|:-----------|:----------------------------------------------------------|:----------|
| `model`    | Coordinate file or list of files                          | None      |
| `mtz`      | MTZ file or list of files with map coefficients           | None      |
| `map`      | CCP4 or MRC map file or list of files                     | None      |
| `diffmap`  | CCP4 or MRC difference map file or list of files          | None      |
| `f`, `phi` | MTZ column labels of the 2mFo-DFc map                     | `FWT`, `PHWT` |
| `df`, `dphi` | MTZ column labels of the mFo-DFc map                    | `DELFWT`, `PHDELWT` |
| `centre`   | View centre as `"CHAIN/RESNUM"` or `"CHAIN/RESNUM/ATOM"`  | None      |
| `tutorial` | Tutorial data set of Moorhen, 1 to 4                      | None      |

### Environment variables

| Variable | Description | Default |
|:---------|:------------|:--------|
| `MOORHEN_JUPYTER_ASSETS` | Folder for the downloaded Moorhen files | `<jupyter data dir>/moorhen_jupyter/1.2.2` |

### Browser support

Moorhen shares memory between threads, so the browser must treat its page as
*cross-origin isolated*. Moorhen does not start without isolation. The
viewer shows a message when isolation is missing.

| Browser             | Viewer inside JupyterLab  | What you do |
|:--------------------|:--------------------------|:------------|
| Chrome, Edge, Brave | Works                     | Nothing. The viewer page is sent with a `Document-Isolation-Policy` header. |
| Safari, Firefox     | Works after one change    | Copy the lines in [jupyter_server_config_example.py](jupyter_server_config_example.py) into `~/.jupyter/jupyter_server_config.py` and restart JupyterLab. |
| Any browser         | Separate tab always works | Open the link from `mj.moorhen_url()`. |

The Safari and Firefox route was tested with those headers in Chrome only.

### Limitations

- `view.save_model()` and `view.get_model()` deliver their result after the
  current cell finishes, not inside it.
- Python cannot yet take a picture of the view, and a saved notebook does
  not keep one.
- `MoorhenView` sends whole files through the notebook connection. Cut very
  large maps to a box around the model first, for example with gemmi.
- `set_slab()` and the `slab` argument use scene settings of Moorhen that
  are not part of its documented interface, so a later Moorhen release may
  change them.
- `show()` and `moorhen_url()` serve the viewer from `127.0.0.1`, so they
  need the browser on the same computer as the kernel. While the kernel
  runs, that local server gives read-only access to the data folder to
  programs on your computer.
- **Open in Moorhen** picks the map columns of an MTZ file automatically.
  Use `MoorhenView` when you need to choose the columns.

## Related packages

- [jupyter-bandicoot](https://github.com/MooersLab/jupyter-bandicoot): Companion project to drive the Bandicoot fork of Coot from a notebook.
- [jupyterlabcctbxsnips](https://github.com/MooersLab/jupyterlabcctbxsnips): Code snippets for crystallographic computing with cctbx in JupyterLab.
- [jupyterlabpymolpysnips](https://github.com/MooersLab/jupyterlabpymolpysnips): Code snippets for making molecular graphics with PyMOL in JupyterLab.
- [Coot](https://github.com/pemsley/coot): Desktop model-building program whose library powers Moorhen.
- [gemmi](https://github.com/project-gemmi/gemmi): Library to convert MTZ files to CCP4 maps and to edit models in the kernel.
- [ipymolstar](https://github.com/molstar/ipymolstar): Jupyter widget for the Mol* viewer, for display without model building.
- [Moorhen](https://github.com/moorhen-coot/Moorhen): Web molecular graphics program that this package displays.
- [nglview](https://github.com/nglviewer/nglview): Jupyter widget for the NGL viewer, for structures and trajectories.

## Contributing

Contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md)
for guidelines on how to submit issues, feature requests, and pull requests.

## License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.
The images and GIFs in [images/](images/) are licensed under CC BY 4.0 — see [images/LICENSE](images/LICENSE).

Moorhen is not stored in this repository. It is downloaded during
installation and is licensed under the BSD-3-Clause license by its developers.
To cite this package, see [CITATION.md](CITATION.md).

## Update table

| Version | Changes                                                      | Date              |
|:---------|:--------------------------------------------------------------|:-------------------|
| 0.1.0   | Initiate project. Added badges, funding, and this update table. | 2026 December 29 |
| 0.2.0   | Renamed the Python package to moorhen_jupyter. Added the MoorhenView widget, the Jupyter server extension, the JupyterLab extension, and the scene and slab options. | 2026 December 29 |

## Sources of funding

- NIH: R01 CA242845
- NIH: R01 AI088011
- NIH: P30 CA225520 (PI: R. Mannel)
- NIH: P20 GM103640 and P30 GM145423 (PI: A. West)

## Acknowledgments

- [Moorhen](https://github.com/moorhen-coot/Moorhen) and its web component, by the Moorhen developers.
- [Coot](https://github.com/pemsley/coot), by Paul Emsley and coworkers.
- [anywidget](https://github.com/manzt/anywidget), by Trevor Manz, for the widget machinery.
- [Project Jupyter](https://jupyter.org) for JupyterLab and IPython.
