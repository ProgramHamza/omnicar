# Documents

Lesson notes from lessons 1–10, in two languages:

- [`sk/`](sk/) — the original notes in Slovak
- [`en/`](en/) — the same notes translated into English

| Lesson | Slovak (`sk/`) | English (`en/`) | What it is |
|---|---|---|---|
| 1–2 | `01_02_elektrina_magnetizmus_vektory.pdf` | `01_02_electricity_magnetism_vectors.pdf` | Charge, current, voltage, resistance, Ohm's law, series and parallel, LED, magnetic field, DC motor, vectors, homework |
| 1–2 | `01_02_elektrina_strucne_poznamky.pdf` | `01_02_electricity_short_notes.pdf` | The same topics as short notes with pictures and examples |
| 3 | `03_esp32_micropython_poznamky.pdf` | `03_esp32_micropython_notes.pdf` | ESP32 and MicroPython, notes and homework |
| 3 | `03_riesenie_domacej_ulohy.pdf` | `03_homework_solution.pdf` | Homework solution (blink an LED once a second) |
| 4 | `04_pwm_cad_poznamky.pdf` | `04_pwm_cad_notes.pdf` | LED on the ESP32, PWM, basics of CAD |
| 5 | `05_plan_hodiny_motory_cad.pdf` | `05_lesson_plan_motors_cad.pdf` | Revision, DC motors, designing the robot in CAD |
| 6 | `06_navigacia_navrh_sonar.pdf` | `06_navigation_design_sonar.pdf` | How a robot finds its way, robot design, sonar |
| 7 | `07_motory_enkodery.pdf` | `07_motors_encoders.pdf` | Motors with encoders, reading datasheets and wiring a part |
| 7 | `07_enkoder_a_regulacia_animacia.html` | `07_encoder_and_control_animation.html` | Interactive animation of an encoder and speed control (open in a browser) |
| 8 | `08_sonar_a_stepper.pdf` | `08_sonar_and_stepper.pdf` | Sonar, stepper motors |
| 9 | `09_sonar_driver_github.pdf` | `09_sonar_driver_github.pdf` | The sonar code line by line, L298N driver, Ohm's law, Git and GitHub, running the radar, installing MicroPython with Thonny, homework |
| 10 | `10_vektory_mecanum_enkodery.pdf` | `10_vectors_mecanum_encoders.pdf` | Wheel speed from RPM, vectors and coordinates, why mecanum wheels drive in any direction, wheel speed table, drive program without encoders, encoder code, homework: wiring the encoders |

Code listings inside the PDFs are the real files from the repo, so their comments stay in Slovak.

## Diagrams (`schematics/`)

| File | Shows |
|---|---|
| `zapojenie_napajanie.svg` | Power and signal wiring with the bench supply |
| `mecanum_pohyby_kolies.svg` | Which way each wheel turns for each move (computed by `mix()`) |
| `telefon_esp32_komunikacia.svg` | What the phone sends and what the ESP32 answers |
| `pwm.svg` | PWM duty |

## Rebuilding the PDFs

The HTML sources are in `source/sk/` and `source/en/`. Edit one, then run (Windows with Microsoft Edge):

```
python docs/build_docs.py            # everything
python docs/build_docs.py 10 en      # only PDFs whose path contains "10" and "en"
```

Lessons 1–7 in Slovak exist only as PDFs (no HTML source).
