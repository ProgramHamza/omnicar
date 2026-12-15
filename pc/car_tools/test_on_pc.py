# test_on_pc.py - overí matematiku mecanum na počítači (bez ESP32):  python pc/car_tools/test_on_pc.py
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "esp32" / "car"))
from mecanum import car_speed, mix  # noqa: E402  (ten istý súbor, ktorý beží v ESP32)


def close(a, b):
    return all(abs(x - y) < 1e-9 for x, y in zip(a, b))


# poradie kolies: FL, FR, RL, RR
assert close(mix(1, 0, 0), (1, 1, 1, 1)), "dopredu: všetky dopredu"
assert close(mix(-1, 0, 0), (-1, -1, -1, -1)), "dozadu: všetky dozadu"
assert close(mix(0, 1, 0), (-1, 1, 1, -1)), "doľava bokom: FL a RR dozadu"
assert close(mix(0, -1, 0), (1, -1, -1, 1)), "doprava bokom"
assert close(mix(0, 0, 1), (-1, 1, -1, 1)), "otočka doľava: ľavá strana dozadu"
assert close(mix(1, 1, 0), (0, 1, 1, 0)), "šikmo dopredu doľava: FL a RR stoja"
# car_speed je opak mix: z rýchlostí kolies späť pohyb auta
assert close(car_speed(0.3, 0.3, 0.3, 0.3)[:2], (0.3, 0)), "všetky 0,3 m/s = auto 0,3 m/s dopredu"
assert close(car_speed(-0.3, 0.3, 0.3, -0.3)[:2], (0, 0.3)), "bokom doľava 0,3 m/s"
vx, vy, w = car_speed(-0.154, 0.154, -0.154, 0.154)
assert close((vx, vy), (0, 0)) and abs(w - 57.3) < 0.5, f"otočka: 0,154 m/s na ramene 0,154 m = 1 rad/s = 57 °/s, vyšlo {w}"
fl, fr, rl, rr = mix(1, 1, 1)
assert max(abs(fl), abs(fr), abs(rl), abs(rr)) <= 1.0, "nikdy viac ako 100 %"
print("Všetky testy prešli")
