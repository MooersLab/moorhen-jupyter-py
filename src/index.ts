/**
 * JupyterLab extension for moorhen-jupyter.
 *
 * - "Open in Moorhen" in the file browser context menu opens the selected model and map
 *   files together in a Moorhen panel in the main work area.
 * - "Moorhen" in the launcher and the command palette opens an empty viewer.
 *
 * The panel shows the wrapper page that the moorhen_jupyter server extension serves at
 * <base_url>moorhen/. Files are read through Jupyter's own <base_url>files/ endpoint.
 */
import { JupyterFrontEnd, JupyterFrontEndPlugin } from '@jupyterlab/application';
import { ICommandPalette, MainAreaWidget } from '@jupyterlab/apputils';
import { PageConfig, URLExt } from '@jupyterlab/coreutils';
import { IFileBrowserFactory } from '@jupyterlab/filebrowser';
import { ILauncher } from '@jupyterlab/launcher';
import { Widget } from '@lumino/widgets';

const COMMAND = 'moorhen-jupyter:open';
const MODEL = ['.pdb', '.ent', '.cif', '.mmcif'];
const MTZ = ['.mtz'];
const MAP = ['.ccp4', '.map', '.mrc'];
const ALL = [...MODEL, ...MTZ, ...MAP];

const extension = (path: string): string => {
  const name = path.toLowerCase().replace(/\.gz$/, '');
  const dot = name.lastIndexOf('.');
  return dot < 0 ? '' : name.slice(dot);
};
const isDifferenceMap = (path: string): boolean => /fofc|diff|delfwt|mfo-dfc/i.test(path) && !/2fofc|2mfo/i.test(path);

/** Query string of the wrapper page for a set of file paths relative to the Jupyter root. */
function buildQuery(paths: string[]): string {
  const base = PageConfig.getBaseUrl();
  const query = new URLSearchParams();
  for (const path of paths) {
    const url = URLExt.join(base, 'files', URLExt.encodeParts(path));
    const ext = extension(path);
    if (MODEL.includes(ext)) {
      query.append('model', url);
    } else if (MAP.includes(ext)) {
      query.append(isDifferenceMap(path) ? 'diffmap' : 'map', url);
    } else {
      // An MTZ file: Moorhen picks the map coefficient columns that it recognises.
      query.append('file', url);
    }
  }
  if (paths.some(path => MODEL.includes(extension(path)))) {
    query.append('scene', 'model-building');
  }
  return query.toString();
}

class MoorhenPanel extends Widget {
  constructor(paths: string[]) {
    super();
    this.addClass('jp-MoorhenPanel');
    void this._start(paths);
  }

  private async _start(paths: string[]): Promise<void> {
    const base = PageConfig.getBaseUrl();
    let problem = '';
    try {
      const response = await fetch(URLExt.join(base, 'moorhen', 'ping'), { credentials: 'same-origin' });
      if (!response.ok) {
        problem = 'The moorhen_jupyter server extension is not running. Install moorhen-jupyter in the ' +
          'Python environment that runs JupyterLab, then restart JupyterLab.';
      } else if (!(await response.json()).assets) {
        problem = 'The Moorhen files are missing. Run "python -m moorhen_jupyter.fetch_assets", then reopen this panel.';
      }
    } catch (error) {
      problem = 'The moorhen_jupyter server extension could not be reached.';
    }
    if (problem) {
      const message = document.createElement('div');
      message.className = 'jp-MoorhenPanel-message';
      message.textContent = problem;
      this.node.appendChild(message);
      return;
    }
    const frame = document.createElement('iframe');
    frame.setAttribute('allow', 'cross-origin-isolated; fullscreen');
    const query = buildQuery(paths);
    frame.src = URLExt.join(base, 'moorhen', 'index.html') + (query ? '?' + query : '');
    this.node.appendChild(frame);
  }
}

const plugin: JupyterFrontEndPlugin<void> = {
  id: 'moorhen-jupyter:plugin',
  description: 'Open models and maps in Moorhen inside JupyterLab.',
  autoStart: true,
  requires: [IFileBrowserFactory],
  optional: [ICommandPalette, ILauncher],
  activate: (
    app: JupyterFrontEnd,
    factory: IFileBrowserFactory,
    palette: ICommandPalette | null,
    launcher: ILauncher | null
  ) => {
    let count = 0;
    const selectedPaths = (): string[] => {
      const browser = factory.tracker.currentWidget;
      if (!browser) {
        return [];
      }
      return Array.from(browser.selectedItems())
        .filter(item => item.type === 'file' && ALL.includes(extension(item.path)))
        .map(item => item.path);
    };

    app.commands.addCommand(COMMAND, {
      label: args => (args['isContextMenu'] ? 'Open in Moorhen' : 'Moorhen'),
      caption: 'Open the Moorhen molecular graphics program',
      isVisible: args => (args['isContextMenu'] ? selectedPaths().length > 0 : true),
      execute: args => {
        const paths = args['isContextMenu'] ? selectedPaths() : ((args['paths'] as string[]) ?? []);
        const panel = new MainAreaWidget({ content: new MoorhenPanel(paths) });
        panel.id = `moorhen-jupyter-${++count}`;
        panel.title.label = paths.length ? `Moorhen: ${paths[0].split('/').pop()}` : 'Moorhen';
        panel.title.closable = true;
        app.shell.add(panel, 'main');
        app.shell.activateById(panel.id);
        return panel;
      }
    });

    // The entry is offered on files only, and only when the selection holds a file that Moorhen can read.
    app.contextMenu.addItem({
      command: COMMAND,
      args: { isContextMenu: true },
      selector: '.jp-DirListing-item[data-isdir="false"]',
      rank: 3
    });
    if (palette) {
      palette.addItem({ command: COMMAND, category: 'Moorhen' });
    }
    if (launcher) {
      launcher.add({ command: COMMAND, category: 'Other', rank: 10 });
    }
  }
};

export default plugin;
