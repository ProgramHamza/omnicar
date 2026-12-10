# sonar.py - HY-SRF05: vzdialenosť pomocou zvuku.
# TRIG dostane 10 us impulz, sonar pípne (40 kHz) a ECHO je zapnuté tak dlho,
# kým sa zvuk nevráti. Zvuk letí 343 m/s, teda 0.0343 cm za mikrosekundu,
# a cestu prejde dvakrát (tam a späť), preto delíme dvomi.
from machine import Pin, time_pulse_us
import time

SOUND_CM_PER_US = 0.0343


class Sonar:
    def __init__(self, trig_pin, echo_pin):
        self.trig = Pin(trig_pin, Pin.OUT, value=0)
        self.echo = Pin(echo_pin, Pin.IN)

    def distance_cm(self):
        """Vráti vzdialenosť v cm, alebo None keď nič nezachytí (nič do ~4 m)."""
        self.trig.value(0)
        time.sleep_us(2)
        self.trig.value(1)
        time.sleep_us(10)
        self.trig.value(0)
        t = time_pulse_us(self.echo, 1, 30000)   # čakáme najviac 30 ms
        if t < 0:                                 # -1 alebo -2 = nič neprišlo
            return None
        return round(t * SOUND_CM_PER_US / 2, 1)
