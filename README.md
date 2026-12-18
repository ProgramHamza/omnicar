# OmniCar

A 3D-printed omnidirectional car with four mecanum wheels, an ESP32 running MicroPython, and a
phone joystick over WiFi. It was built during a robotics course; the lesson notes (in Slovak) are in `docs/`.

The car drives forward, backward, sideways, diagonally and spins on the spot. Two servos turn
two ultrasonic sensors (front and rear), and the car brakes by itself before hitting a wall.

## Where things are

| Folder | What is inside |
|---|---|
| [`esp32/`](esp32/) | Code that runs **on the ESP32** (MicroPython) |
| [`esp32/car/`](esp32/car/) | The car: motors, mecanum mixing, sonars, servos, WiFi web server, phone page, tests |
| [`esp32/sonar_radar/`](esp32/sonar_radar/) | Servo sweeps a sonar 0–180° and sends `angle,cm` lines over USB |
| [`pc/`](pc/) | Code that runs **on the computer** (normal Python) |
| [`pc/sonar_radar/`](pc/sonar_radar/) | Radar window that draws what the sonar sees |
| [`pc/car_tools/`](pc/car_tools/) | Fake car for coding the phone app without hardware, and a test of the wheel maths |
| [`cad/`](cad/) | 3D models, versions v1 to v4. **Print v4** ([`cad/omnicar_v4/print/`](cad/omnicar_v4/print/)) |
| [`docs/`](docs/) | Lesson notes as PDF, wiring diagrams as SVG |

## Quick start

**Phone-controlled car**
1. Wire it as in [`docs/schematics/zapojenie_napajanie.svg`](docs/schematics/zapojenie_napajanie.svg) and the pin table in [`esp32/car/config.py`](esp32/car/config.py).
2. Set the step-down converter to 5.0 V **before** connecting the ESP32.
3. Upload everything in `esp32/car/` to the ESP32 with Thonny (see [`esp32/README.md`](esp32/README.md)).
4. Run `test_motors.py` (wheels in the air), then `test_moves.py` (on the floor).
5. Reset the ESP32, connect the phone to WiFi `OmniCar` (password in `config.py`), open `http://192.168.4.1`.

**Sonar radar**
1. Upload `esp32/sonar_radar/main.py` to the ESP32 as `main.py`.
2. On the PC: `pip install -r pc/requirements.txt`, close Thonny, run `python pc/sonar_radar/sonar_pc.py`.

**No hardware?** `python pc/car_tools/fake_car.py` and open `http://localhost:8000`.

## Documents (Slovak)

- Lessons 1–10 (electricity, ESP32 and MicroPython, PWM, CAD, motors, sonar, encoders, stepper motors, motor driver, GitHub, vectors and mecanum wheels): `docs/01_…` to `docs/10_…`, listed in [`docs/README.md`](docs/README.md).

## Hardware

ESP32 DevKit, 2× L298N, 4× DFRobot FIT0450 motor with encoder, 4× mecanum wheel, 2× SG90 servo,
2× HY-SRF05 sonar, Mini-360 step-down, bench power supply (later 2× 2S 18650 packs).
Pins are in [`esp32/car/config.py`](esp32/car/config.py), wiring in [`docs/schematics/`](docs/schematics/).
