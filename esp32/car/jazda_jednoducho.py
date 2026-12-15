# jazda_jednoducho.py - najjednoduchší program na jazdu: dopredu, dozadu, doľava a doprava bokom.
# Rýchlosť zadávaš v metroch za sekundu a počas jazdy sa vypisuje, ako rýchlo sa naozaj ide.
#
# Nič zložité: žiadne triedy, žiadne vzorce. Štyri motory a pre každý pohyb
# napíšeme rovno, ktorým smerom sa má točiť každé koleso.
#
# Potrebuje v ESP32: config.py, motor.py, encoder.py, mecanum.py.
# Spusti v Thonny (F5). Auto daj najprv na krabičku, aby kolesá boli vo vzduchu.
#
# Ako sa točia kolesá (+ = dopredu, - = dozadu), pohľad zhora:
#
#   dopredu        dozadu         doľava bokom     doprava bokom
#   FL+  FR+       FL-  FR-       FL-  FR+         FL+  FR-
#   RL+  RR+       RL-  RR-       RL+  RR-         RL-  RR+
#
# Bokom: kolesá na uhlopriečke (FL a RR, FR a RL) sa točia rovnako.
#
# Ako z m/s spravíme výkon motora:
#   naplno (100 %) ide koleso asi MAX_SPEED_MPS. Keď chceme 0,2 m/s a max je 0,5 m/s,
#   dáme 0,2 / 0,5 = 0,4, teda 40 %. Je to len odhad: na zemi, s batériou alebo
#   do kopca ide auto pomalšie. Preto vypisujeme skutočnú rýchlosť z enkóderov.

import time

import config
from encoder import Encoder
from mecanum import car_speed
from motor import Motor

RYCHLOST_MPS = 0.2     # rýchlosť auta v metroch za sekundu (0,2 m/s = 20 cm za sekundu)
CAS = 2.0              # koľko sekúnd trvá jeden pohyb
VYPIS_MS = 250         # ako často vypisovať rýchlosť

# Najvyššia rýchlosť kolesa pri 100 %. Z datasheetu: 160 ot/min * obvod 0,188 m / 60 = 0,50 m/s.
# Kalibrácia: daj RYCHLOST_MPS = 1 (= naplno), pozri, akú rýchlosť auto vypíše, a napíš ju sem.
MAX_SPEED_MPS = 0.50

# Štyri kolesá: každé má svoj enkóder a motor. Motor enkóderu hlási smer.
mena = ("FL", "FR", "RL", "RR")
enkodery = [Encoder(config.ENCODER_PINS[m]) for m in mena]
fl, fr, rl, rr = [Motor(m, enc) for m, enc in zip(mena, enkodery)]


def na_vykon(mps):
    """Z m/s spraví číslo pre motor (-1 až 1)."""
    return mps / MAX_SPEED_MPS          # motor.set() si to sám oreže, keby to bolo viac ako 1


def kolesa(a, b, c, d):
    """Nastaví všetky štyri kolesá naraz v poradí FL, FR, RL, RR (rýchlosti v m/s)."""
    fl.set(na_vykon(a))
    fr.set(na_vykon(b))
    rl.set(na_vykon(c))
    rr.set(na_vykon(d))


def dopredu(v=RYCHLOST_MPS):
    kolesa(v, v, v, v)


def dozadu(v=RYCHLOST_MPS):
    kolesa(-v, -v, -v, -v)


def dolava(v=RYCHLOST_MPS):
    kolesa(-v, v, v, -v)


def doprava(v=RYCHLOST_MPS):
    kolesa(v, -v, -v, v)


def stoj():
    kolesa(0, 0, 0, 0)


def vypis_rychlost():
    """Zmeria rýchlosť každého kolesa a vypočíta z nich rýchlosť celého auta."""
    for enc in enkodery:
        enc.update()
    v = [enc.speed_mps() for enc in enkodery]          # rýchlosti kolies v m/s
    vx, vy, w = car_speed(*v)                          # pohyb celého auta
    print("kolesá FL {:+.2f} FR {:+.2f} RL {:+.2f} RR {:+.2f} m/s   |   auto: dopredu {:+.2f} m/s, "
          "doľava {:+.2f} m/s, otáčanie {:+.0f} °/s".format(*v, vx, vy, w))


def jazdi(meno, pohyb, cas=CAS):
    """Spustí pohyb, počas neho vypisuje rýchlosť a potom zastaví."""
    print("---", meno, "chcem", RYCHLOST_MPS, "m/s")
    pohyb()
    start = time.ticks_ms()
    while time.ticks_diff(time.ticks_ms(), start) < cas * 1000:
        time.sleep_ms(VYPIS_MS)
        vypis_rychlost()
    stoj()
    time.sleep(0.7)


# ---------- Program: každý pohyb raz ----------
try:
    jazdi("dopredu", dopredu)
    jazdi("dozadu", dozadu)
    jazdi("doľava", dolava)
    jazdi("doprava", doprava)
    print("hotovo")
finally:
    stoj()   # aj keď stlačíš Stop v Thonny alebo nastane chyba, motory sa zastavia
