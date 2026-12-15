# motor_live.py - jeden motor, rýchlosť meníš za behu a vidíš ticky, otáčky a rýchlosť kolesa.
# Zapojenie: L298N IN1 -> GPIO 25, IN2 -> GPIO 26, motor na OUT1 OUT2,
#            enkóder A -> GPIO 21 a B -> GPIO 14, každý cez delič 1k / 2k (enkóder má 5 V),
#            enkóder VCC na 5 V, všetky GND spolu (ESP32, L298N, zdroj, enkóder).
# Potrebuje v ESP32: config.py, motor.py, encoder.py.
# Spusti v Thonny (F5) a do konzoly píš číslo a Enter:
#    50   = 50 % dopredu      -80 = 80 % dozadu      0 = stoj      q = koniec
#
# Rýchlosť sa nemení naraz, ale postupne (RAMP_STEP každých 20 ms). Prudká zmena,
# napríklad z 80 % dopredu na 80 % dozadu, zoberie veľký prúd naraz a ESP32 sa môže reštartovať.
import select
import sys
import time

import config
from encoder import Encoder
from motor import Motor

RAMP_STEP = 0.04            # o koľko sa rýchlosť zmení za 20 ms: z 0 na 100 % asi za pol sekundy
PRINT_MS = 500              # ako často vypisovať

motor = Motor("FL")         # piny 25 a 26 z config.py
enc = Encoder(config.ENCODER_PINS["FL"], config.ENCODER_B_TEST)   # A = 21, B = 14

keyboard = select.poll()            # "je v konzole niečo napísané?" bez čakania
keyboard.register(sys.stdin, select.POLLIN)
typed = ""
target = 0.0                # rýchlosť, ktorú si napísal
current = 0.0               # rýchlosť, ktorú motor práve má (pomaly sa blíži k target)
last_print = time.ticks_ms()
print("Píš rýchlosť v % (napr. 50, -80, 0) a Enter. q = koniec.")
print("Kalibrácia: pri 0 otoč kolesom rukou presne 10-krát, počet / 10 = ticky na otáčku")
print("(v config.py je COUNTS_PER_WHEEL_REV =", config.COUNTS_PER_WHEEL_REV, ")")

try:
    while True:
        # 1. prečítaj písmená z klávesnice, ak nejaké sú (program sa nezastaví)
        while keyboard.poll(0):
            ch = sys.stdin.read(1)
            if ch in "\r\n":
                if typed == "q":
                    raise KeyboardInterrupt
                if typed:
                    try:
                        target = max(-100, min(100, int(typed))) / 100
                        print("cieľ", int(target * 100), "%")
                    except ValueError:
                        print("napíš číslo od -100 do 100")
                typed = ""
            else:
                typed += ch

        # 2. pomaly priblíž skutočnú rýchlosť k cieľu
        if current < target:
            current = min(target, current + RAMP_STEP)
        elif current > target:
            current = max(target, current - RAMP_STEP)
        motor.set(current)

        # 3. každú pol sekundu vypíš ticky, otáčky a rýchlosť
        if time.ticks_diff(time.ticks_ms(), last_print) >= PRINT_MS:
            last_print = time.ticks_ms()
            rpm = enc.update()
            print("počet {:7d}   ticky/s {:6.0f}   {:6.1f} ot/min   {:5.2f} m/s".format(
                enc.count, enc.ticks_per_s, rpm, enc.speed_mps()))
        time.sleep_ms(20)
finally:
    motor.stop()
    print("stop")
