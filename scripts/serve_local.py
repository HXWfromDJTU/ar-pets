"""Serve the dependency-free AR demo to devices on the local network."""

from argparse import ArgumentParser
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import signal
import subprocess
import threading


PROJECT_ROOT = Path(__file__).resolve().parent.parent
PUBLIC_ROOT = PROJECT_ROOT / "public"
STYLESHEET = PROJECT_ROOT / "app" / "globals.css"


class DemoRequestHandler(SimpleHTTPRequestHandler):
    def send_stylesheet(self, include_body: bool) -> None:
        stylesheet = STYLESHEET.read_text(encoding="utf-8")
        stylesheet = stylesheet.replace("@import 'tailwindcss';\n", "", 1)
        payload = stylesheet.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/css; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        if include_body:
            self.wfile.write(payload)

    def do_GET(self) -> None:
        if self.path.split("?", 1)[0] == "/styles.css":
            self.send_stylesheet(include_body=True)
            return
        super().do_GET()

    def do_HEAD(self) -> None:
        if self.path.split("?", 1)[0] == "/styles.css":
            self.send_stylesheet(include_body=False)
            return
        super().do_HEAD()

    def guess_type(self, path: str) -> str:
        suffix = Path(path).suffix.lower()
        if suffix == ".usdz":
            return "model/vnd.usdz+zip"
        if suffix == ".glb":
            return "model/gltf-binary"
        return super().guess_type(path)

    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


def local_ip() -> str | None:
    for interface in ("en0", "en1", "en2"):
        result = subprocess.run(
            ["ipconfig", "getifaddr", interface],
            capture_output=True,
            check=False,
            text=True,
        )
        if result.returncode == 0 and result.stdout.strip():
            return result.stdout.strip()
    return None


parser = ArgumentParser(description=__doc__)
parser.add_argument("--port", type=int, default=3000)
arguments = parser.parse_args()

handler = partial(DemoRequestHandler, directory=str(PUBLIC_ROOT))
server = ThreadingHTTPServer(("0.0.0.0", arguments.port), handler)
server.daemon_threads = True
phone_address = local_ip()

print(f"Mac:    http://127.0.0.1:{arguments.port}")
if phone_address:
    print(f"iPhone: http://{phone_address}:{arguments.port}")
print("Press Ctrl+C to stop the local demo.")

stopping = False


def stop_server(_signal_number: int, _frame: object) -> None:
    global stopping
    if stopping:
        return
    stopping = True
    print("\nLocal demo stopped.")
    threading.Thread(target=server.shutdown, daemon=True).start()


signal.signal(signal.SIGINT, stop_server)
signal.signal(signal.SIGTERM, stop_server)

try:
    server.serve_forever()
finally:
    server.server_close()
