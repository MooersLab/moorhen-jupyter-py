import sys, time, subprocess, os, signal, io
import nbformat
import moorhen_jupyter as jm
from playwright.sync_api import sync_playwright
from PIL import Image
root="/home/claude/jm/spike/test/jl"
W,H=1200,760
def session(code, kwargs, fn):
    for f in os.listdir(root):
        if f.endswith(".ipynb"): os.remove(os.path.join(root,f))
    jm.start_server("/home/claude/jm/spike/test/data")
    html = jm.show(height=560, **kwargs)._repr_html_()
    nb = nbformat.v4.new_notebook()
    c = nbformat.v4.new_code_cell(code, execution_count=1)
    c.outputs=[nbformat.v4.new_output("execute_result", {"text/html": html, "text/plain": "<IFrame>"}, execution_count=1)]
    nb.cells=[c]
    nbformat.write(nb, root+"/moorhen_demo.ipynb")
    subprocess.run(["jupyter","trust",root+"/moorhen_demo.ipynb"],check=True,capture_output=True)
    jl=subprocess.Popen(["jupyter","lab","--no-browser","--allow-root","--port=8899","--ServerApp.token=tok","--ServerApp.root_dir="+root],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,preexec_fn=os.setsid)
    try:
        time.sleep(8)
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True,
                args=["--no-sandbox","--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
            pg = b.new_page(viewport={"width":W,"height":H})
            pg.goto("http://127.0.0.1:8899/lab/tree/moorhen_demo.ipynb?token=tok")
            pg.wait_for_selector(".jp-Notebook", timeout=60000)
            try: pg.click("button:has-text('No Kernel')", timeout=8000)
            except Exception: pass
            try: pg.click(".jp-Notification-Toast-Close, .Toastify__close-button", timeout=4000)
            except Exception: pass
            time.sleep(1.5)
            f=None
            for _ in range(60):
                fr=[x for x in pg.frames if str(jm.server._server.server_address[1]) in x.url]
                if fr: f=fr[0]; break
                time.sleep(1)
            f.wait_for_function("window.moorhenReady===true || window.moorhenFailed", timeout=90000)
            time.sleep(9)  # status line hides after 8 s
            box=pg.locator("iframe").bounding_box()
            if box["x"] > 300:   # the JupyterLab file browser is open: collapse it
                pg.mouse.click(16,54); time.sleep(1.5); box=pg.locator("iframe").bounding_box()
            fn(pg,f,box)
            b.close()
    finally:
        os.killpg(os.getpgid(jl.pid), signal.SIGTERM); jm.stop_server()
def shot(pg): return Image.open(io.BytesIO(pg.screenshot())).convert("RGB")
