# Documents

Lesson notes from lessons 1–10, in Slovak.

| File | What it is |
|---|---|
| `01_02_elektrina_magnetizmus_vektory.pdf` | Lessons 1–2: charge, current, voltage, resistance, Ohm's law, series and parallel, LED, magnetic field, DC motor, vectors, homework |
| `01_02_elektrina_strucne_poznamky.pdf` | Lessons 1–2: the same topics as short notes with pictures and examples |
| `03_esp32_micropython_poznamky.pdf` | Lesson 3: ESP32 and MicroPython, notes and homework |
| `03_riesenie_domacej_ulohy.pdf` | Lesson 3: homework solution (blink an LED once a second) |
| `04_pwm_cad_poznamky.pdf` | Lesson 4: LED on the ESP32, PWM, basics of CAD |
| `05_plan_hodiny_motory_cad.pdf` | Lesson 5 plan: revision, DC motors, designing the robot in CAD |
| `06_navigacia_navrh_sonar.pdf` | Lesson 6: how a robot finds its way, robot design, sonar |
| `07_motory_enkodery.pdf` | Lesson 7: motors with encoders, reading datasheets and wiring a part |
| `07_enkoder_a_regulacia_animacia.html` | Lesson 7: interactive animation of an encoder and speed control (open in a browser) |
| `08_sonar_a_stepper.pdf` | Notes from lesson 8: sonar, stepper motors |
| `09_sonar_driver_github.pdf` | Lesson 9: the sonar code line by line, L298N driver datasheet, Ohm's law, Git and GitHub, running the radar, installing MicroPython on a new ESP32 with Thonny, homework (sonar, CAD, GitHub) |
| `10_vektory_mecanum_enkodery.pdf` | Lesson 10: wheel speed from RPM, vectors and coordinates, why mecanum wheels drive in any direction, wheel speed table, drive program without encoders, encoder code, homework: wiring the encoders |

## Diagrams (`schematics/`)

| File | Shows |
|---|---|
| `zapojenie_napajanie.svg` | Power and signal wiring with the bench supply |
| `mecanum_pohyby_kolies.svg` | Which way each wheel turns for each move (computed by `mix()`) |
| `telefon_esp32_komunikacia.svg` | What the phone sends and what the ESP32 answers |
| `pwm.svg` | PWM duty |

## Rebuilding the PDFs

Edit the HTML in `source/`, then `python docs/build_docs.py` (Windows with Microsoft Edge).
