
import json
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

BASE_DIR = Path(__file__).parent
LOG_FILE = BASE_DIR / "clicks.txt"


def write_click(square: int, client_time: str) -> str:
    """Функция записи времени нажатия в TXT-файл."""
    now = datetime.now().isoformat(timespec="milliseconds")
    line = f"{now}\tквадрат={square}\tвремя_клиента={client_time}\n"
    with LOG_FILE.open("a", encoding="utf-8") as f:
        f.write(line)
    print("Записано:", line.strip())
    return line


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body, content_type="application/json; charset=utf-8"):
        data = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            html = (BASE_DIR / "index.html").read_text(encoding="utf-8")
            self._send(200, html, "text/html; charset=utf-8")
        elif self.path == "/favicon.ico":
            self._send(204, "", "image/x-icon")
        else:
            self._send(404, '{"error": "not found"}')

    def do_POST(self):
        if self.path != "/log":
            self._send(404, '{"error": "not found"}')
            return
        length = int(self.headers.get("Content-Length", 0))
        try:
            payload = json.loads(self.rfile.read(length) or b"{}")
            square = int(payload.get("square", -1))
            client_time = str(payload.get("client_time", ""))
            write_click(square, client_time)
            self._send(200, '{"status": "ok"}')
        except Exception as e:
            self._send(400, json.dumps({"error": str(e)}))

    def log_message(self, *args):
        pass  # убираем шум в консоли


if __name__ == "__main__":
    server = ThreadingHTTPServer(("0.0.0.0", 8000), Handler)
    print("Сервер запущен: http://localhost:8000")
    server.serve_forever()

