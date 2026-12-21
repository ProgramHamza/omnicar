# encoder.py - počíta ticky z enkódera a z nich vypočíta otáčky, rýchlosť a prejdenú dráhu kolesa.
#
# Čo je tick: na osi motora je malý magnet a vedľa neho dva snímače (A a B).
# Keď sa magnet otáča, snímač A sa zapína a vypína: na pine vidíme obdĺžnikové impulzy.
# Každý nábeh impulzu (0 -> 1) je jeden tick. Motor dá 8 tickov na otáčku,
# a keďže prevodovka spomaľuje 120-krát, jedna otáčka KOLESA je 8 * 120 = 960 tickov.
#
# Smer: snímač B je posunutý o štvrť impulzu. Keď A ide 0 -> 1 a B je práve 0,
# točí sa jedným smerom; keď je B 1, opačným. Bez B smer berieme z toho, ako motor točíme.
#
# Prepočty (pre 960 tickov na otáčku a koleso s priemerom 60 mm):
#   otáčky za minútu = ticky za sekundu / 960 * 60
#   obvod kolesa     = 3,14 * 60 mm = 188 mm   (o toľko auto popojde za 1 otáčku kolesa)
#   rýchlosť [m/s]   = otáčky za sekundu * obvod
#   príklad: 1600 tickov/s -> 1,67 ot/s -> 100 ot/min -> 1,67 * 0,188 = 0,31 m/s
import math
import time

from machine import Pin

import config

WHEEL_CIRCUMFERENCE_M = math.pi * config.WHEEL_DIAMETER_MM / 1000   # obvod kolesa v metroch


class Encoder:
    """Jeden enkóder. pin_b je nepovinný: bez neho nastavuj direction (+1 / -1) sám."""

    def __init__(self, pin_a, pin_b=None, counts_per_rev=config.COUNTS_PER_WHEEL_REV):
        self.count = 0                    # všetky ticky od začiatku, + dopredu, - dozadu
        self.direction = 1                # smer pre enkóder bez pinu B
        self.counts_per_rev = counts_per_rev
        self.rpm = 0.0                    # posledné vypočítané otáčky kolesa za minútu
        self.ticks_per_s = 0.0
        self._a = Pin(pin_a, Pin.IN)
        self._b = Pin(pin_b, Pin.IN) if pin_b is not None else None
        self._last_count = 0
        self._last_ms = time.ticks_ms()
        handler = self._tick_with_b if self._b else self._tick
        # hard=True: funkcia sa zavolá hneď pri ticku, aj keď ich príde 2500 za sekundu.
        # V takej funkcii sa nesmie vytvárať nič nové (žiadne zoznamy, texty), len sčítať čísla.
        # Staršie verzie MicroPythonu pre ESP32 hard=True nepoznajú a hlásia
        # "extra keyword arguments given". Vtedy použijeme obyčajné prerušenie:
        # funguje tiež, len pri plnej rýchlosti môže pár tickov vynechať.
        try:
            self._a.irq(trigger=Pin.IRQ_RISING, handler=handler, hard=True)
        except TypeError:
            self._a.irq(trigger=Pin.IRQ_RISING, handler=handler)

    def _tick(self, pin):
        self.count += self.direction

    def _tick_with_b(self, pin):
        # B povie smer. Ak sa pri jazde dopredu počíta do mínusu, prehoď znamienka.
        self.count += -1 if self._b.value() else 1

    def update(self):
        """Volaj pravidelne (napr. každých 100-500 ms). Vypočíta otáčky od posledného volania."""
        now = time.ticks_ms()
        dt_ms = time.ticks_diff(now, self._last_ms)
        if dt_ms <= 0:
            return self.rpm
        ticks = self.count - self._last_count
        self.ticks_per_s = ticks * 1000 / dt_ms
        self.rpm = self.ticks_per_s / self.counts_per_rev * 60
        self._last_count, self._last_ms = self.count, now
        return self.rpm

    def speed_mps(self):
        """Rýchlosť obvodu kolesa v m/s (z posledného update)."""
        return self.rpm / 60 * WHEEL_CIRCUMFERENCE_M

    def distance_m(self):
        """Koľko metrov koleso prešlo od začiatku (alebo od reset)."""
        return self.count / self.counts_per_rev * WHEEL_CIRCUMFERENCE_M

    def reset(self):
        self.count = 0
        self._last_count = 0
