# test_on_pc.py - overí matematiku mecanum na počítači (bez ESP32):  python pc/car_tools/test_on_pc.py
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "esp32" / "car"))
from mecanum import mix  # noqa: E402  (ten istý súbor, ktorý beží v ESP32)


def close(a, b):
    return all(abs(x - y) < 1e-9 for x, y in zip(a, b))


# poradie kolies: FL, FR, RL, RR
assert close(mix(1, 0, 0), (1, 1, 1, 1)), "dopredu: všetky dopredu"
assert close(mix(-1, 0, 0), (-1, -1, -1, -1)), "dozadu: všetky dozadu"
assert close(mix(0, 1, 0), (-1, 1, 1, -1)), "doľava bokom: FL a RR dozadu"
assert close(mix(0, -1, 0), (1, -1, -1, 1)), "doprava bokom"
assert close(mix(0, 0, 1), (-1, 1, -1, 1)), "otočka doľava: ľavá strana dozadu"
assert close(mix(1, 1, 0), (0, 1, 1, 0)), "šikmo dopredu doľava: FL a RR stoja"
fl, fr, rl, rr = mix(1, 1, 1)
assert max(abs(fl), abs(fr), abs(rl), abs(rr)) <= 1.0, "nikdy viac ako 100 %"
print("Všetky testy prešli")
