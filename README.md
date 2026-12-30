# OmniCar: learn robotics from scratch by building a car

This repository has what you need to start with robotics and learn the fundamentals: lesson notes, wiring
diagrams, 3D models to print and working code. It starts with what electric current is and ends with a robot
you built yourself.

That robot is OmniCar, a 3D-printed car with four mecanum wheels, an ESP32 running MicroPython and a phone
joystick over WiFi. It drives forward, backward, sideways, diagonally and spins on the spot. Two servos turn two
ultrasonic sensors (front and rear), and the car brakes by itself before hitting a wall.

The notes come from a real robotics course. They were written in Slovak and are also translated into English (`docs/en/`). The READMEs are in English.

## What you will learn

- **Electricity:** voltage, current, resistance, Ohm's law, series and parallel circuits, reading a datasheet
- **Programming a microcontroller:** MicroPython on the ESP32, pins, PWM
- **Motors:** DC motors, the L298N driver, encoders, speed control, stepper motors, servos
- **Sensors:** measuring distance with ultrasound and drawing it as a radar
- **3D design:** basics of CAD, designing the car body and printing it
- **Maths you can see working:** vectors, and why mecanum wheels can drive in any direction
- **Tools:** Thonny, Git and GitHub

## Start here

Go through the lessons in order. You don't need to know anything about electronics beforehand.

| Lesson | Topic | Notes in English | Notes in Slovak | Try it |
|---|---|---|---|---|
| 1–2 | Electricity, magnetism, vectors | [full](docs/en/01_02_electricity_magnetism_vectors.pdf), [short](docs/en/01_02_electricity_short_notes.pdf) | [full](docs/sk/01_02_elektrina_magnetizmus_vektory.pdf), [short](docs/sk/01_02_elektrina_strucne_poznamky.pdf) | Homework at the end of the full notes |
| 3 | ESP32 and MicroPython | [notes](docs/en/03_esp32_micropython_notes.pdf) | [notes](docs/sk/03_esp32_micropython_poznamky.pdf) | Blink an LED once a second (solution: [en](docs/en/03_homework_solution.pdf), [sk](docs/sk/03_riesenie_domacej_ulohy.pdf)) |
| 4 | PWM and basics of CAD | [notes](docs/en/04_pwm_cad_notes.pdf) | [notes](docs/sk/04_pwm_cad_poznamky.pdf) | Change the frequency and brightness of an LED ([PWM diagram](docs/schematics/pwm.svg)) |
| 5 | DC motors, designing the robot | [lesson plan](docs/en/05_lesson_plan_motors_cad.pdf) | [lesson plan](docs/sk/05_plan_hodiny_motory_cad.pdf) | Sketch your robot from above |
| 6 | How a robot finds its way, sonar | [notes](docs/en/06_navigation_design_sonar.pdf) | [notes](docs/sk/06_navigacia_navrh_sonar.pdf) | |
| 7 | Motors with encoders, wiring a part from its datasheet | [notes](docs/en/07_motors_encoders.pdf) | [notes](docs/sk/07_motory_enkodery.pdf) | Encoder animation ([en](docs/en/07_encoder_and_control_animation.html), [sk](docs/sk/07_enkoder_a_regulacia_animacia.html); download it and open it in a browser) |
| 8 | Sonar, stepper motors, shapes in CAD | [notes](docs/en/08_sonar_and_stepper.pdf) | [notes](docs/sk/08_sonar_a_stepper.pdf) | |
| 9 | Sonar code line by line, L298N driver, Git and GitHub | [notes](docs/en/09_sonar_driver_github.pdf) | [notes](docs/sk/09_sonar_driver_github.pdf) | Run the [sonar radar](pc/sonar_radar/) |
| 10 | Vectors, mecanum wheels, encoder code | [notes](docs/en/10_vectors_mecanum_encoders.pdf) | [notes](docs/sk/10_vektory_mecanum_enkodery.pdf) | Drive the car with [`jazda_bez_enkoderov.py`](esp32/car/jazda_bez_enkoderov.py) ([wheel diagram](docs/schematics/mecanum_pohyby_kolies.svg)) |

**After the lessons:** the finished car is a base for your own experiments, such as remote control, navigation or
SLAM (building a map while driving). Navigation and SLAM are not programmed here yet.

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
| [`docs/`](docs/) | Lesson notes as PDF in Slovak (`sk/`) and English (`en/`), wiring diagrams as SVG |

## Build and run the car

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

## Hardware

ESP32 DevKit, 2× L298N, 4× DFRobot FIT0450 motor with encoder, 4× mecanum wheel, 2× SG90 servo,
2× HY-SRF05 sonar, Mini-360 step-down, bench power supply (later 2× 2S 18650 packs).
Pins are in [`esp32/car/config.py`](esp32/car/config.py), wiring in [`docs/schematics/`](docs/schematics/).
