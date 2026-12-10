# PC code (normal Python 3)

Run everything from the repository root.

```
pip install -r pc/requirements.txt
```

| Command | What it does |
|---|---|
| `python pc/sonar_radar/sonar_pc.py` | Radar window. Reads `angle,cm` lines from the ESP32 over USB. Close Thonny first (only one program can use the port). Port can be given: `... sonar_pc.py COM5` |
| `python pc/sonar_radar/sonar_pc.py --demo` | Radar with fake data, no hardware needed |
| `python pc/car_tools/fake_car.py` | Fake car: open `http://localhost:8000` and drive with the mouse. Prints what each wheel would do. Use it to vibecode `esp32/car/index.html` without the car |
| `python pc/car_tools/test_on_pc.py` | Checks the mecanum maths in `esp32/car/mecanum.py` |
| `python docs/build_docs.py` | Rebuilds the PDFs in `docs/` (Windows + Microsoft Edge) |

The car tools import `esp32/car/mecanum.py` and serve `esp32/car/index.html` directly, so they always
test the same code that runs on the ESP32.
