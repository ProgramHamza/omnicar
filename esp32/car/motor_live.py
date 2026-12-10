# motor_live.py - jeden motor, rýchlosť meníš za behu a vidíš otáčky z enkódera.
# Zapojenie: L298N IN1 -> GPIO 25, IN2 -> GPIO 26, motor na OUT1 OUT2,
#            enkóder A -> GPIO 14 a B -> GPIO 27, každý cez delič 1k / 2k (enkóder má 5 V),
#            enkóder VCC na 5 V, všetky GND spolu.
# Spusti v Thonny (F5) a do konzoly píš číslo a Enter:
#    50   = 50 % dopredu      -80 = 80 % dozadu      0 = stoj      q = koniec
import select
import sys
import time

from machine import Pin

import config
from motor import Motor

ENC_A, ENC_B = 14, 27       # piny enkódera (27 je v aute motor FR, tu ho ešte nepoužívame)
COUNTS_PER_WHEEL_REV = 0    # 0 = ešte nevieme. Zisti: otoč koleso rukou presne 10-krát
                            # a vydeľ "počet" desiatimi. Potom sa ukazujú otáčky za minútu.

motor = Motor("FL")         # piny 25 a 26 z config.py
a = Pin(ENC_A, Pin.IN)
b = Pin(ENC_B, Pin.IN)
count = 0                   # koľko impulzov prišlo, + dopredu, - dozadu


def on_pulse(pin):
    """Zavolá sa sama pri každom impulze z enkódera (prerušenie)."""
    global count
    count += -1 if b.value() else 1   # B povie smer. Ak je smer naopak, prehoď znamienko.


a.irq(trigger=Pin.IRQ_RISING, handler=on_pulse)

keyboard = select.poll()            # "je v konzole niečo napísané?" bez čakania
keyboard.register(sys.stdin, select.POLLIN)
typed = ""
last_count, last_ms = 0, time.ticks_ms()
print("Píš rýchlosť v % (napr. 50, -80, 0) a Enter. q = koniec.")

try:
    while True:
        # 1. prečítaj písmená z klávesnice, ak nejaké sú (program sa nezastaví)
        while keyboard.poll(0):
            ch = sys.stdin.read(1)
            if ch in "\r\n":
                if typed == "q":
                    raise KeyboardInterrupt
                try:
                    motor.set(int(typed) / 100)
                    print("rýchlosť", typed, "%")
                except ValueError:
                    print("napíš číslo od -100 do 100")
                typed = ""
            else:
                typed += ch

        # 2. každú pol sekundu vypíš, koľko impulzov prišlo a aké sú otáčky
        now = time.ticks_ms()
        dt = time.ticks_diff(now, last_ms)
        if dt >= 500:
            pulses = count - last_count
            line = "počet {:7d}   impulzov/s {:6.0f}".format(count, pulses * 1000 / dt)
            if COUNTS_PER_WHEEL_REV:
                rpm = pulses / COUNTS_PER_WHEEL_REV / (dt / 60000)
                line += "   otáčky kolesa {:5.1f} ot/min".format(rpm)
            print(line)
            last_count, last_ms = count, now
        time.sleep_ms(20)
finally:
    motor.stop()
    print("stop")
