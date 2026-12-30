"""Run the server from a shell:  python -m moorhen_jupyter --data /path/to/files --port 8765"""
import argparse
import threading

from .server import moorhen_url, start_server, stop_server

parser = argparse.ArgumentParser(description="Serve Moorhen with cross-origin isolation headers.")
parser.add_argument("--data", default=".", help="folder with models and maps (default: current folder)")
parser.add_argument("--port", type=int, default=8765)
parser.add_argument("--no-isolate", action="store_true", help="omit the isolation headers (Moorhen will not start)")
args = parser.parse_args()
start_server(args.data, args.port, isolate=not args.no_isolate)
print("Moorhen is at", moorhen_url(tutorial=1), "\nPress Ctrl-C to stop.")
try:
    threading.Event().wait()
except KeyboardInterrupt:
    stop_server()
