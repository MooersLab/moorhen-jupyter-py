"""Download the Moorhen web component and its assets from the npm registry.

Run once after cloning:  python -m moorhen_jupyter.fetch_assets
Node.js is not needed. The download is about 48 MB and unpacks to about 80 MB.
The files go to a shared folder (see paths.shared_assets_dir) that every Python
environment on this computer uses, so one download serves the kernel and JupyterLab.
"""
import base64
import hashlib
import io
import json
import sys
import tarfile
import urllib.request

from ._version import MOORHEN_VERSION
from .paths import shared_assets_dir

REGISTRY = "https://registry.npmjs.org/moorhen/"
TOP_LEVEL = ("moorhen.js", "501.moorhen.js", "854.moorhen.js", "moorhen.js.LICENSE.txt")


def main(version=MOORHEN_VERSION):
    SITE = shared_assets_dir()
    SITE.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(REGISTRY + version) as response:
        dist = json.load(response)["dist"]
    print(f"Downloading moorhen {version} from {dist['tarball']} ...")
    with urllib.request.urlopen(dist["tarball"]) as response:
        blob = response.read()
    algorithm, expected = dist["integrity"].split("-", 1)
    actual = base64.b64encode(hashlib.new(algorithm, blob).digest()).decode()
    if actual != expected:
        sys.exit("Checksum mismatch. Nothing was unpacked.")
    count = 0
    with tarfile.open(fileobj=io.BytesIO(blob), mode="r:gz") as tar:
        for member in tar:
            if not member.isfile():
                continue
            name = member.name
            if name in ("package/" + t for t in TOP_LEVEL):
                relative = name[len("package/"):]
            elif name.startswith("package/public/MoorhenAssets/"):
                relative = name[len("package/public/"):]
            else:
                continue
            target = (SITE / relative).resolve()
            if SITE.resolve() not in target.parents:
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(tar.extractfile(member).read())
            count += 1
    print(f"Unpacked {count} files into {SITE}")


if __name__ == "__main__":
    main(*sys.argv[1:2])
