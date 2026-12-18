# ESP32 code (MicroPython)

Everything here runs on the ESP32, not on the PC.

## Setup (once)

1. Flash MicroPython for ESP32 onto the board (https://micropython.org/download/ESP32_GENERIC/).
2. Install [Thonny](https://thonny.org). Bottom right: choose **MicroPython (ESP32)** and the COM port.
   If no port shows up, install the USB driver for the board's chip (CP210x or CH340).
3. *View → Files*. The top half is the PC, the bottom half is the ESP32.

## `car/` – the mecanum car

| File | What it does |
|---|---|
| `config.py` | **All settings**: pins, motor directions, minimum power, WiFi name and password |
| `motor.py` | One DC motor on one L298N channel, speed −1 … +1 |
| `mecanum.py` | `mix()` turns forward / sideways / turn into four wheel speeds; `MecanumDrive` with `forward()`, `left()`, `diagonal()`, `spin_left()` … |
| `sonar.py` | HY-SRF05 distance in cm |
| `servo_sg90.py` | SG90 servo angle 0–180° |
| `main.py` | Starts automatically: WiFi access point, web server for the phone, safety stop, sonars, auto-brake |
| `index.html` | Phone page with two joysticks and a speed slider |
| `test_motors.py` | First test: each wheel spins forward for 1 s (wheels in the air) |
| `test_moves.py` | Second test: all moves for 1 s each (car on the floor) |
| `jazda_bez_enkoderov.py` | Drive without encoders: forward, backward, right, left, diagonal forward-right (needs only config.py and motor.py) |
| `jazda_jednoducho.py` | Simplest drive program: forward, backward, left and right sideways; speed in m/s, prints the measured speed of each wheel and of the car (needs config, motor, encoder, mecanum) |
| `encoder.py` | Counts encoder ticks; gives wheel RPM, speed in m/s and distance |
| `motor_live.py` | One motor: type the speed in Thonny while it runs, see ticks, RPM and m/s (needs encoder.py) |

Upload: select all files in `car/` in the PC half, right click → **Upload to /**.
Run a test: open it from the ESP32 half and press F5. `main.py` runs by itself after every reset;
press Stop (Ctrl+C) in Thonny before uploading something new.

When the ESP32 is connected over USB, unplug its VIN from the 5 V step-down.

## `sonar_radar/` – sonar on a servo

`main.py` sweeps the servo 0→180→0 and prints one line per angle: `angle,distance_cm`
(`-1` = nothing seen). Upload it as `main.py`, then run the radar on the PC
(see [`../pc/sonar_radar/README.md`](../pc/sonar_radar/README.md)).
Note: it is a `main.py` too, so it replaces the car program on the board. Keep one of them at a time.
