# Contributing to moorhen-jupyter-py

Thank you for considering a contribution to **moorhen-jupyter-py**!
The following guidelines help keep the process smooth for everyone.

## Reporting bugs

If you find a bug, please open an issue using the
[bug report template](https://github.com/MooersLab/moorhen-jupyter-py/issues/new?template=bug_report.md).

Include:

- A clear, descriptive title.
- Steps to reproduce the problem.
- Expected and actual behavior.
- Your environment (OS, browser, Python version, JupyterLab version, package version).

## Suggesting features

Feature ideas are welcome. Please open an issue using the
[feature request template](https://github.com/MooersLab/moorhen-jupyter-py/issues/new?template=feature_request.md).

Describe the problem you want to solve, your proposed solution,
and any alternatives you considered.

## Development setup

1. Fork and clone the repository:

   ```bash
   git clone https://github.com/<your-fork>/moorhen-jupyter-py.git
   cd moorhen-jupyter-py
   ```

2. Create an environment and install the package in editable mode:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install ipykernel jupyterlab -e .
   python -m moorhen_jupyter.fetch_assets
   ```

   An editable install does not register the two extensions. Register them
   by hand in the same environment:

   ```bash
   jupyter labextension develop . --overwrite
   jupyter server extension enable moorhen_jupyter
   ```

3. Rebuild the JupyterLab extension after you change `src/index.ts`. This
   step needs Node.js 18 or newer:

   ```bash
   echo "nodeLinker: node-modules" > .yarnrc.yml   # only if the file is missing
   jlpm install
   jlpm build
   ```

   Commit the rebuilt files in `moorhen_jupyter/labextension/` with your
   change, so that users can install without Node.js.

4. Test your change by hand. The project does not have an automated test
   suite yet. Run all cells of `examples/moorhen_demo.ipynb` in Chrome and
   confirm that the tutorial model and its maps appear, that
   `view.save_model()` writes a file, and that **Open in Moorhen** in the
   file browser opens a panel.

## Pull request process

1. Create a feature branch from `main`:

   ```bash
   git checkout -b feature/your-feature-name
   ```

2. Make your changes in small, focused commits.

3. Push your branch and open a pull request against `main`.

4. Fill in the pull request template completely.

5. Wait for a maintainer review. Address any feedback promptly.

## Commit message conventions

Use the following format:

```
<type>: <short summary>

<optional body explaining the "why">
```

Types: `feat`, `fix`, `docs`, `style`, `refactor`, `test`, `chore`.

## Code style

- Follow the existing code style in the repository.
- Use only the Python standard library in `server.py`, `paths.py`, and
  `fetch_assets.py`.
- Do not commit the Moorhen files or `node_modules/`. The `.gitignore`
  file excludes them.

## Code of conduct

This project follows the [Contributor Covenant Code of Conduct](CODE_OF_CONDUCT.md).
By participating, you agree to uphold this code. Please report
unacceptable behavior to blaine-mooers@ou.edu.
