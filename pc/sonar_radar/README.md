# ESP32 sonar

An HC-SR04 ultrasonic sensor on an SG90 servo sweeps 0°–180° and the PC draws a green radar screen.

Wiring (same pins as the car's front sonar): TRIG = GPIO 19, ECHO = GPIO 34 (through the 1k/2k divider), servo signal = GPIO 17, servo power from 5V/VIN.

## 1. Upload `esp32/sonar_radar/main.py` to the ESP32 (Thonny)

1. Connect the ESP32 with USB-C and in Thonny choose *Run → Configure interpreter → MicroPython (ESP32)* and the right port.
2. Open `main.py`, then *File → Save as… → MicroPython device*, name it exactly `main.py`.
   A file called `main.py` on the device runs automatically at every boot.
3. Press the ESP32 reset button (or Stop/Restart in Thonny). The servo centres, then starts sweeping.

## 2. Run the radar on the PC

**Close Thonny first (or at least disconnect it)** - only one program can use a COM port at a time.

```
pip install pyserial pygame
python pc/sonar_radar/sonar_pc.py COM5
```

- Without an argument the script looks for an ESP32-like port (CP210x, CH340, CH9102, USB Serial, USB JTAG) and prints all ports.
- Test the screen without hardware: `python pc/sonar_radar/sonar_pc.py --demo`
- Range: start with `--range 70` (any value from 10 cm), or zoom with `+` / `-` (5 cm steps below 50 cm, 10 cm up to 100 cm, then 50 cm). Rings adapt to the range.
- Red dots stay on screen until the sweep passes the same angle again. `C` clears them, `Esc` quits.
- If left and right are swapped, set `FLIP = True` at the top of `sonar_pc.py`.

Serial protocol: one line per measurement, `angle,distance_cm` (e.g. `90,123.4`, or `45,-1` when nothing is seen). 90 = straight ahead, 0 = right, 180 = left.

## 3. Calibrate the servo (`DUTY_MIN` / `DUTY_MAX`)

The servo gets a pulse of 0.5–2.5 ms every 20 ms: `duty = pulse_ms / 20 * 1023`, so 0.5 ms ≈ 26 and 2.5 ms ≈ 128.
SG90 servos differ, so check the ends:

1. In Thonny's shell, test: `servo.duty(26)` and `servo.duty(128)` (after running `main.py` stop it first with Stop).
2. If the servo buzzes or hits its stop at an end, move that value towards the middle by 2–3 (e.g. `DUTY_MIN = 30`).
3. If it doesn't reach a full 0° or 180°, move the value outwards.
4. Check that 90° (`servo.duty(77)`) points straight ahead; the sensor should be mounted so.
5. Put the final numbers at the top of `main.py`.
