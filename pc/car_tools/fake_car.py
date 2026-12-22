# fake_car.py - "auto naoko" na počítači. Na vibekódovanie ovládača bez auta.
#   python pc/car_tools/fake_car.py      potom v prehliadači otvor http://localhost:8000
# Robí to isté čo main.py v ESP32 (posiela index.html, prijíma /cmd a /look),
# ale namiesto motorov len vypíše, čo by kolesá robili.
import json
import random
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

CAR_CODE = Path(__file__).resolve().parents[2] / "esp32" / "car"   # kód auta pre ESP32
sys.path.insert(0, str(CAR_CODE))
from mecanum import mix  # noqa: E402  (ten istý súbor, ktorý beží v ESP32)

HERE = CAR_CODE                     # odtiaľ berieme index.html
PORT = 8000

# Vymyslená izba pre radar: stena 120 cm vpredu, krabica vľavo, stena vpravo
SWEEP = list(range(-60, 61, 10)) + list(range(50, -60, -10))
fake_scan = {}
step = 0


def fake_distance(deg):
    if 20 <= deg <= 40:
        d = 45                                   # krabica vľavo vpredu
    elif deg <= -40:
        d = 70                                   # stena vpravo
    else:
        d = 120                                  # stena vpredu
    return None if random.random() < 0.05 else round(d + random.uniform(-3, 3), 1)


def number(params, key, low, high):
    try:
        return max(low, min(high, float(params.get(key, ["0"])[0])))
    except ValueError:
        return 0.0


class FakeCar(BaseHTTPRequestHandler):
    def reply(self, status, content_type, body):
        data = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        url = urlparse(self.path)
        params = parse_qs(url.query)
        if url.path == "/":
            self.reply(200, "text/html; charset=utf-8", (HERE / "index.html").read_text("utf-8"))
        elif url.path == "/cmd":
            vx, vy = number(params, "x", -1, 1), number(params, "y", -1, 1)
            w, s = number(params, "r", -1, 1), number(params, "s", 0, 1)
            if vx or vy or w:
                wheels = " ".join(f"{n}={v * s:+.2f}" for n, v in zip(("FL", "FR", "RL", "RR"), mix(vx, vy, w)))
                print(f"x={vx:+.2f} y={vy:+.2f} r={w:+.2f} s={s:.2f}  ->  {wheels}")
            global step
            looking = SWEEP[step % len(SWEEP)]
            step += 1
            fake_scan[looking] = fake_distance(looking)
            front = [d for b, d in fake_scan.items() if abs(b) <= 20 and d is not None]
            fake = {"front": min(front) if front else None, "rear": None, "a": looking,
                    "scan": sorted([b, d] for b, d in fake_scan.items())}
            self.reply(200, "application/json", json.dumps(fake))
        elif url.path == "/look":
            print("servo", params.get("side", ["front"])[0], "->", params.get("a", ["90"])[0], "stupňov")
            self.reply(200, "application/json", "{}")
        else:
            self.reply(404, "text/plain", "nie je")

    def log_message(self, *args):
        pass                      # nevypisuj každú požiadavku, len pohyby vyššie


if __name__ == "__main__":
    print(f"Auto naoko beží: http://localhost:{PORT}   (Ctrl+C = koniec)")
    ThreadingHTTPServer(("0.0.0.0", PORT), FakeCar).serve_forever()
