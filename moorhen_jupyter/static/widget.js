// Front end of MoorhenView. It owns an iframe with the Moorhen wrapper page and relays
// commands from Python to that page and the replies back.

function jupyterBaseUrl() {
  try {
    const config = JSON.parse(document.getElementById("jupyter-config-data").textContent);
    return config.baseUrl || "/";
  } catch (err) {
    return null;          // not JupyterLab or Notebook 7 (for example VS Code)
  }
}

// Prefer the page served by the Jupyter server extension because it also works when the
// browser and the kernel are on different computers. Fall back to the kernel's own server.
async function choosePage(localUrl) {
  const base = jupyterBaseUrl();
  if (base) {
    try {
      const response = await fetch(base + "moorhen/ping", { credentials: "same-origin" });
      if (response.ok && (await response.json()).assets) {
        return new URL(base + "moorhen/index.html", window.location.href).href;
      }
    } catch (err) { /* the extension is not installed */ }
  }
  return localUrl;
}

async function render({ model, el }) {
  const note = document.createElement("div");
  note.style.cssText = "font: 12px sans-serif; color: var(--jp-ui-font-color2, #555); padding: 2px 0;";
  const frame = document.createElement("iframe");
  frame.style.cssText = `width: 100%; height: ${model.get("height")}px; border: 0;`;
  frame.setAttribute("allow", "cross-origin-isolated; fullscreen");
  el.append(frame, note);

  const showStatus = () => { note.textContent = model.get("status"); };
  model.on("change:status", showStatus);
  showStatus();

  const page = await choosePage(model.get("local_url"));
  if (!page) {
    note.textContent = "Moorhen is not available. Run:  python -m moorhen_jupyter.fetch_assets";
    return;
  }
  const viewId = Math.random().toString(36).slice(2);   // tells this view apart from other views of the widget
  let frameReady = false;
  const waiting = [];
  const post = (content, buffers) => {
    // Binary file contents arrive as DataViews. Put each one back into its file entry.
    const args = content.args || {};
    if (args.files) {
      args.files = args.files.map((file) => (file.buffer === undefined ? file
        : { ...file, data: buffers[file.buffer].buffer.slice(buffers[file.buffer].byteOffset,
                                 buffers[file.buffer].byteOffset + buffers[file.buffer].byteLength) }));
    }
    frame.contentWindow.postMessage({ moorhenJupyter: true, id: content.id, cmd: content.cmd, args }, "*");
  };
  const onCustom = (content, buffers) => {
    if (content.view && content.view !== viewId) return;   // meant for another view
    if (frameReady) post(content, buffers);
    else waiting.push([content, buffers]);
  };
  const onMessage = (event) => {
    const message = event.data;
    if (event.source !== frame.contentWindow || !message || message.moorhenJupyter !== true) return;
    if (message.event === "ready") {
      frameReady = true;
      model.send({ event: "ready", view: viewId });
      while (waiting.length) post(...waiting.shift());
    } else if (message.event === "failed") {
      model.send({ event: "failed", error: message.error });
    } else if (message.id !== undefined) {
      model.send({ id: message.id, ok: message.ok, result: message.result, error: message.error });
    }
  };
  window.addEventListener("message", onMessage);
  model.on("msg:custom", onCustom);
  frame.src = page + (model.get("query") ? "?" + model.get("query") : "");

  return () => {
    window.removeEventListener("message", onMessage);
    model.off("msg:custom", onCustom);
    model.off("change:status", showStatus);
  };
}

export default { render };
