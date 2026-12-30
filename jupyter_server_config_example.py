# Only needed for Safari and Firefox. Chromium browsers (Chrome, Edge, Brave) work without it.
# Copy these lines into ~/.jupyter/jupyter_server_config.py and restart JupyterLab.
# They make the JupyterLab page itself cross-origin isolated so that the Moorhen iframe can be isolated too.
# Side effect: JupyterLab extensions that load images or scripts from other web sites may stop loading them.
c.ServerApp.tornado_settings = {
    "headers": {
        "Cross-Origin-Opener-Policy": "same-origin",
        "Cross-Origin-Embedder-Policy": "require-corp",
    }
}
