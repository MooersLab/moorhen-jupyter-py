# Image sources

- `architecture.dot` makes `../architecture.svg`: `dot -Tsvg images/src/architecture.dot -o images/architecture.svg`
- `make_gifs.py` with `gif_session.py` makes `../demo-rotate.gif`, `../demo-zoom.gif`, `../demo-mutate.gif`,
  and `../notebook-screenshot.png`. The scripts open a notebook in JupyterLab 4 in headless Chrome through
  Playwright, move the mouse over the viewer, and assemble the screen captures with Pillow. The paths at the top
  of `gif_session.py` point at the test folders of the machine that made the images, so edit them before you run
  `python make_gifs.py rotate`, `zoom`, `mutate`, or `hero`. The data are copies of Moorhen tutorial data set 1
  (`MoorhenAssets/tutorials/`) named `t1.pdb` and `t1.mtz`.
- `../lab-panel.png` is a capture of the same JupyterLab after selecting `t1.pdb` and `t1.mtz` in the file
  browser and choosing **Open in Moorhen** from the context menu.
